"""Daily and weekly reach snapshots at individual completed IFVG triggers."""
from datetime import datetime,timedelta
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import stamp,bound_minute_prefix,htf_context_geometry,m1_ifvg_chronology
from fede_2026_m1_period_liquidity import bound_inventory
from fede_2026_m1_objective_ladder import TRIGGERS

MIN=timedelta(minutes=1)

def from_observer(*,output,prefix_rows,record_id,htf_history):
    if htf_history is None:raise ValueError("Period snapshots require bound history")
    p=output["payload"]
    if digest(p)!=output["payload_sha256"]:raise ValueError("Period observer integrity mismatch")
    matches=[(o,c) for o in p["observations"] if o["cadence"]==60
        for c in o["candidate_geometry"] if c["record_id"]==record_id]
    if len(matches)!=1:raise ValueError("Period candidate unavailable")
    o,c=matches[0];i=c["identity"];cut=stamp(datetime.fromisoformat(p["cut"]))
    if digest(i)!=record_id or i["cut"]!=p["cut"] or i["config_sha256"]!=p["config_sha256"] or i["cadence"]!=60:
        raise ValueError("Period candidate identity mismatch")
    bars=bound_minute_prefix(p,prefix_rows,o["completed_bars"])
    chrono=m1_ifvg_chronology(bars=bars,cut=cut,candidate=c)
    h=htf_context_geometry(payload=p,minute_prefix=bars,prefix_rows=prefix_rows,
        history=htf_history,include_period_parts=True)
    return reconstruct(parts=h["period_parts"],origin=bars[0].start,cut=cut,chronology=chrono,
        record_id=record_id,observer_payload_sha256=output["payload_sha256"],history_sha256=h["history_sha256"],
        history_available_at=htf_history["payload"]["available_at"],days=htf_history["payload"].get("nominal_prior_weekdays",5))


def reconstruct(*,parts,origin,cut,chronology,record_id,observer_payload_sha256,history_sha256,history_available_at,days):
    """Internal projection of already validated period parts and candidate chronology."""
    known=stamp(datetime.fromisoformat(history_available_at))
    if not origin<=known<=cut:raise ValueError("Period history unavailable at decision")
    snaps={};cache={}
    chrono=chronology
    for trigger in TRIGGERS:
        if chrono[trigger] is None:snaps[trigger]=None;continue
        t=stamp(datetime.fromisoformat(chrono[trigger]))
        if known>t:
            snaps[trigger]=dict(status="history_not_declared_available_at_trigger",cut=t.isoformat(),
                inventory=None,snapshot_sha256=None)
            continue
        if t not in cache:
            n=(t-parts[-1][0]["timestamp"])//MIN
            if not 0<n<=len(parts[-1]) or parts[-1][n-1]["timestamp"]+MIN!=t:
                raise ValueError("Trigger absent from period prefix")
            cache[t]=bound_inventory(parts[:-1]+[parts[-1][:n]],origin=origin,cut=t,days=days,
                include_reach=True,record_id=record_id,observer_payload_sha256=observer_payload_sha256,
                history_sha256=history_sha256,history_available_at=known.isoformat())
        s=dict(status="completed_prefix_geometry_only",trigger=trigger,cut=t.isoformat(),
            inventory=cache[t],historical_snapshot_not_observer_receipt=True,
            current_declaration_cut=t==cut)
        s["snapshot_sha256"]=digest(s);snaps[trigger]=s
    return dict(record_id=record_id,observer_payload_sha256=observer_payload_sha256,
        history_sha256=history_sha256,decision_cut=cut.isoformat(),snapshots=snaps,
        actual_receipt_authenticated=False,source_trigger_selected=None,execution_authorized=False)
