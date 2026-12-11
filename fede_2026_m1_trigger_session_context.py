"""Independent completed-prefix opening snapshots; no synthetic observer receipt."""
from datetime import datetime
from fede_2026_bound_context_review import digest
from fede_historical_geometry import events
from fede_2026_model_review_contract import (stamp,bound_minute_prefix,htf_context_geometry,m1_ifvg_chronology)
from fede_2026_m1_session_opening_context import MIN,rebase,project
from fede_2026_m1_objective_ladder import TRIGGERS
from fede_2026_source_schedule import review_source_schedule

def reconstruct(*,current_session,minute_prefix,cut,candidate,chronology,history_sha256,history_available_at):
    # Verify the complete supplied geometry first; all snapshots below recompute
    # from truncated prefixes, never filter a later inventory by time labels.
    _,_,offset,_=rebase(current_session=current_session,minute_prefix=minute_prefix,
        cut=cut,candidate=candidate,chronology=chronology)
    known=stamp(datetime.fromisoformat(history_available_at))
    if not minute_prefix[0].start<=known<=cut:raise ValueError("History unavailable at decision")
    snaps={};cache={}
    for trigger in TRIGGERS:
        observed=chronology[trigger]
        if observed is None:snaps[trigger]=None;continue
        t=stamp(datetime.fromisoformat(observed))
        if known>t:
            snaps[trigger]=dict(status="history_not_declared_available_at_trigger",cut=t.isoformat(),
                geometry=None,snapshot_sha256=None)
            continue
        schedule=review_source_schedule(t)
        decision_schedule=review_source_schedule(cut)
        if (schedule["phase"]!="operating_window" or schedule["source_window"]!=decision_schedule["source_window"]
                or schedule["ny_calendar_date"]!=decision_schedule["ny_calendar_date"]):
            snaps[trigger]=dict(status="outside_current_source_window",cut=t.isoformat(),
                geometry=None,snapshot_sha256=None)
            continue
        if t not in cache:
            n=(t-minute_prefix[0].start)//MIN
            if not 0<n<=len(minute_prefix) or minute_prefix[n-1].start+MIN!=t:
                raise ValueError("Trigger absent from prefix")
            local=minute_prefix[:n];expanded=current_session[:offset+n]
            ident=dict(candidate["identity"],cut=t.isoformat())
            idx=ident["gap_index"]
            comparators=sorted(e["kind"] for e in events(local,60)
                if e["reference_index"]==idx and e["index"]==n-1 and
                   e["kind"] in ("ifvg_first_wick","ifvg_first_strict_close"))
            c=dict(candidate,identity=ident,record_id=digest(ident),comparators=comparators)
            chrono=m1_ifvg_chronology(bars=local,cut=t,candidate=c)
            geometry=project(current_session=expanded,minute_prefix=local,cut=t,candidate=c,
                chronology=chrono,history_sha256=history_sha256,history_available_at=history_available_at)
            # The earlier identity is a reconstruction, not a persisted observer record.
            geometry.pop("record_id")
            cache[t]=dict(status="completed_prefix_geometry_only",cut=t.isoformat(),
                original_record_id=candidate["record_id"],reconstructed_identity_sha256=c["record_id"],
                reconstructed_identity_not_observer_receipt=True,completed_minutes=n,
                expanded_minutes=len(expanded),chronology=chrono,geometry=geometry)
        result=dict(cache[t],trigger=trigger,history_sha256=history_sha256)
        result["snapshot_sha256"]=digest(result)
        snaps[trigger]=result
    return dict(record_id=candidate["record_id"],history_sha256=history_sha256,
        decision_cut=cut.isoformat(),snapshots=snaps,actual_receipt_authenticated=False,
        source_trigger_selected=None,source_selection_confirmed=False,execution_authorized=False)

def from_observer(*,output,prefix_rows,record_id,htf_history):
    if htf_history is None:raise ValueError("Trigger context requires bound history")
    p=output["payload"]
    if digest(p)!=output["payload_sha256"]:raise ValueError("Trigger context observer integrity mismatch")
    matches=[(o,c) for o in p["observations"] if o["cadence"]==60
        for c in o["candidate_geometry"] if c["record_id"]==record_id]
    if len(matches)!=1:raise ValueError("Trigger candidate unavailable")
    o,c=matches[0];i=c["identity"];cut=stamp(datetime.fromisoformat(p["cut"]))
    if digest(i)!=record_id or i["cut"]!=p["cut"] or i["config_sha256"]!=p["config_sha256"] or i["cadence"]!=60:
        raise ValueError("Trigger candidate identity mismatch")
    bars=bound_minute_prefix(p,prefix_rows,o["completed_bars"])
    h=htf_context_geometry(payload=p,minute_prefix=bars,prefix_rows=prefix_rows,
        history=htf_history,include_session_prefix=True)
    result=reconstruct(current_session=h["session_prefix"],minute_prefix=bars,cut=cut,candidate=c,
        chronology=m1_ifvg_chronology(bars=bars,cut=cut,candidate=c),
        history_sha256=h["history_sha256"],history_available_at=htf_history["payload"]["available_at"])
    return dict(**result,observer_payload_sha256=output["payload_sha256"])
