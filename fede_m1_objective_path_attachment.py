"""Read-only FVG path geometry for an explicitly declared M1 objective.

Historical path comparators are reused as engineering diagnostics only.
Existing risk/position evidence is never rewritten or promoted.
"""
from datetime import datetime
from fede_2026_m1_objective_risk_binding import review_objective_risk
from fede_2026_model_review_contract import bound_minute_prefix
from fede_2026_position_management_review import utc
from fede_historical_target_path_review import normalize,project,path_view
from fede_local_journal_store import digest,canonical
from fede_2026_bound_context_review import digest as source_digest
from fede_day17_19_execution_review import ticks
from fede_2026_opportunity_ledger_review import ident

def review(*,objective_binding_sha256,output,prefix_rows,record_id,context_packet,plan,selection,htf_history=None):
    base=review_objective_risk(output=output,prefix_rows=prefix_rows,record_id=record_id,
        context_packet=context_packet,plan=plan,selection=selection,htf_history=htf_history)
    d=base["objective_declaration"]
    if objective_binding_sha256!=base["objective_declaration_sha256"] or source_digest(d)!=objective_binding_sha256:
        raise ValueError("Objective declaration binding mismatch")
    p=output["payload"];cut=utc(datetime.fromisoformat(p["cut"]))
    if utc(datetime.fromisoformat(d["known_at"]))!=cut:
        raise ValueError("Objective and observer cutoff mismatch")
    found=[o for o in p["observations"] if o["cadence"]==60 and
           any(c["record_id"]==record_id for c in o["candidate_geometry"])]
    if len(found)!=1:raise ValueError("M1 observation absent or ambiguous")
    minute=bound_minute_prefix(p,prefix_rows,found[0]["completed_bars"])
    raw=[dict(timestamp=b.start,open=b.open,high=b.high,low=b.low,close=b.close) for b in minute]
    data,origin,cut=normalize(raw,cut)
    risk=base["declared_risk_review"]["risk_plan"]
    side=risk["side"];entry=risk["entry_ticks"];close=ticks(data[-1]["close"])
    roles=d["roles"];ref=roles["final"]["price_ticks"]
    tp=d.get("final_tp",roles["final"])["price_ticks"]
    mid=None if roles["intermediate"] is None else roles["intermediate"]["price_ticks"]
    h,_,gaps,refs=project(data,cut)
    ids={r["reference_id"] for r in refs}
    def describe(anchor,target):
        if target is None:return None
        distance=side*(target-anchor)
        if distance<=0:
            return dict(anchor_ticks=anchor,target_ticks=target,distance_ticks=distance,
                        status="not_forward_from_anchor",timeframes=None)
        return dict(anchor_ticks=anchor,target_ticks=target,distance_ticks=distance,
            status="geometry_only",timeframes=path_view(data,gaps,anchor,target,side,cut,None,ids))
    paths=dict(close_to_reference=describe(close,ref),entry_to_reference=describe(entry,ref),
               entry_to_declared_tp=describe(entry,tp),entry_to_intermediate=describe(entry,mid))
    # The final point, actual declared TP and intermediate remain distinct.
    # An HTF objective does not expand the observed FVG prefix by implication.
    body=dict(format="fede_m1_objective_path_attachment/v1",record_id=record_id,
        objective_declaration_sha256=objective_binding_sha256,observer_payload_sha256=output["payload_sha256"],
        observer_prefix_sha256=p["prefix_sha256"],minute_prefix_sha256=h,
        risk_plan_sha256=d["risk_plan_sha256"],history_sha256=d["history_sha256"],
        origin=origin.isoformat(),cut=cut.isoformat(),observer_received_at=p["received_at"],
        direction=side,final_level_id=roles["final"]["level_id"],
        intermediate_level_id=None if roles["intermediate"] is None else roles["intermediate"]["level_id"],
        directional_offset_ticks=side*(tp-ref),paths=paths,
        coverage_scope="observer_completed_minute_prefix_only",
        prior_external_fvg_inventory_included=False,planned_entry_is_fill=False,
        source_target_rule_confirmed=False,source_obstacle_rule_confirmed=False,
        source_single_gap_rule_confirmed=False,source_eligibility=None,
        intrabar_order_resolved=False,execution_authorized=False,trade_signal=False,
        backtest_trade=False,live_order=False)
    return dict(body,attachment_sha256=digest(body))

def from_store(*,store,row_hash):
    """Reproduce a saved objective risk record under its existing store lock.

    No evidence kind or database schema change; result is a separate report.
    Historical rows can be selected after later observer events have arrived.
    """
    from fede_m1_evidence_store import restore
    from fede_local_journal_ui import strict_json
    ident(row_hash)
    with store.transaction():
        history=store._history()
        matches=[r for r in history if r["row_hash"]==row_hash and r["kind"]=="objective_risk"]
        if len(matches)!=1:raise ValueError("Persisted objective risk record absent")
        row=matches[0];q=restore(row["input"])
        seq=q.pop("observer_seq");anchor=q.pop("observer_row_hash")
        parent=store.observer.db.execute("SELECT output,row_hash FROM observer_events WHERE seq=?",(seq,)).fetchone()
        if parent is None or parent[1]!=anchor:raise ValueError("Observer anchor mismatch")
        out=review(output=strict_json(parent[0]),prefix_rows=store.observer.observer.rows[:seq],
                   objective_binding_sha256=row["result"]["objective_declaration_sha256"],**q)
        body={k:v for k,v in out.items() if k!="attachment_sha256"}
        body.update(evidence_row_hash=row_hash,observer_row_hash=anchor,observer_seq=seq,
                    persisted_record_verified=True)
        return dict(body,attachment_sha256=digest(body))

def export(*,store,row_hash,destination):
    from fede_local_journal_backup import write_new
    from pathlib import Path
    out=from_store(store=store,row_hash=row_hash)
    write_new(Path(destination),canonical(out).encode("utf-8"))
    return out
