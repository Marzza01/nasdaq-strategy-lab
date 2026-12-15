"""Read-only path attachment for a fixed, economically declared M2 dossier.

The sequence formation counts remain independent from spatial path counts.
No historical or 2026 source rule, eligibility or execution is inferred.
"""
from fede_m2_dossier417 import M2Store,replay
from fede_m2_sequence416 import decode_request
from fede_historical_target_path_review import normalize,project,path_view
from fede_day17_19_execution_review import ticks
from fede_local_journal_store import digest,canonical
from fede_2026_opportunity_ledger_review import ident

def review(*,request,economic_binding_sha256,request_sha256):
    if digest(request)!=request_sha256:
        raise ValueError("M2 request binding mismatch")
    base=replay(request)
    e=base.get("economic")
    if e is None:raise ValueError("Declared M2 economics required")
    if economic_binding_sha256!=e["economic_sha256"] or digest({k:v for k,v in e.items() if k!="economic_sha256"})!=economic_binding_sha256:
        raise ValueError("M2 economic binding mismatch")
    s=base["sequence"]
    q=decode_request(request["review"])
    data,origin,cut=normalize(q["bars"],q["cut"])
    h,_,gaps,refs=project(data,cut)
    if h!=s["prefix_sha256"] or cut.isoformat()!=s["cut"] or e["sequence_sha256"]!=s["review_sha256"]:
        raise ValueError("M2 prefix or sequence mismatch")
    side=q["side"];entry=e["entry_ticks"];close=ticks(data[-1]["close"])
    o=e["objectives"];ref=o["final_reference_ticks"];tp=o["final_target_ticks"];mid=o["intermediate_ticks"]
    ids={r["reference_id"] for r in refs}
    def describe(anchor,target):
        distance=side*(target-anchor)
        if distance<=0:return dict(anchor_ticks=anchor,target_ticks=target,distance_ticks=distance,status="not_forward_from_anchor",timeframes=None)
        return dict(anchor_ticks=anchor,target_ticks=target,distance_ticks=distance,status="geometry_only",
                    timeframes=path_view(data,gaps,anchor,target,side,cut,None,ids))
    paths=dict(close_to_reference=describe(close,ref),entry_to_reference=describe(entry,ref),
               entry_to_declared_tp=describe(entry,tp),entry_to_intermediate=describe(entry,mid))
    body=dict(format="fede_m2_objective_path_attachment/v1",request_sha256=request_sha256,
        economic_sha256=economic_binding_sha256,sequence_sha256=s["review_sha256"],plan_sha256=e["plan_sha256"],
        prefix_sha256=h,origin=origin.isoformat(),cut=cut.isoformat(),instrument=base["instrument"],feed_id=base["feed_id"],
        contract_review_sha256=base.get("contract_review",{}).get("review_sha256"),
        volume_review_sha256=base.get("volume_review",{}).get("review_sha256"),
        direction=side,trigger=request["economic_plan"]["trigger"],poi_reference_id=s["poi_reference_id"],
        trigger_reference_id=s["trigger_reference_id"],final_reference_id=o["final_reference_id"],
        intermediate_reference_id=o["intermediate_reference_id"],directional_offset_ticks=o["target_offset_ticks"],
        sequence_formation_comparisons=s["geometry_review"]["path_comparisons"],paths=paths,
        existing_manual_blockers=s["manual_review"]["blockers"],existing_geometry_blockers=s["geometry_review"]["blockers"],
        existing_economic_blockers=e["blockers"],coverage_scope="m2_completed_minute_prefix_only",
        prior_external_fvg_inventory_included=False,planned_entry_is_fill=False,
        source_path_selector=None,source_target_rule_confirmed=False,source_obstacle_rule_confirmed=False,
        source_single_gap_rule_confirmed=False,source_eligibility=None,provider_authenticated=False,
        intrabar_order_resolved=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(body,attachment_sha256=digest(body))

def from_store(*,store,row_hash):
    ident(row_hash)
    if not isinstance(store,M2Store):raise ValueError("Verified M2 store required")
    with store.transaction():
        rows=store._rows()
        found=[r for r in rows if r["row_hash"]==row_hash]
        if len(found)!=1:raise ValueError("M2 dossier revision absent")
        row=found[0]
        e=row["result"].get("economic")
        if e is None:raise ValueError("Persisted M2 economics required")
        out=review(request=row["request"],economic_binding_sha256=e["economic_sha256"],request_sha256=digest(row["request"]))
        body={k:v for k,v in out.items() if k!="attachment_sha256"}
        body.update(dossier_id=row["dossier_id"],dossier_revision=row["revision"],evidence_row_hash=row_hash,persisted_record_verified=True)
        return dict(body,attachment_sha256=digest(body))

def export(*,store,row_hash,destination):
    from pathlib import Path
    from fede_local_journal_backup import write_new
    out=from_store(store=store,row_hash=row_hash)
    write_new(Path(destination),canonical(out).encode("utf-8"))
    return out
