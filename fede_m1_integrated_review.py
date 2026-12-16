"""One read-only M1 research packet, with independently labelled geometry and declarations."""
from datetime import datetime
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import observer_m1_review,bound_minute_prefix
from fede_2026_m1_abstention_review import review as abstention
from fede_structure_liquidity_poi_tool import from_observer as structural,compare
from fede_block_geometry_tool import block,overlap,block_at
from fede_bias_htf_smt_tool import review as bias_local,from_observer as bias_history
from fede_local_journal_store import encode

def review(*,output,prefix_rows,record_id,htf_history=None,context_packet=None,plan=None,selection=None,
           daily=None,nq=None,es=None,liquidity_poi=None,block_pivot_id=None,overlap_pair=None,block_selection_at=None):
    if block_selection_at is not None and block_pivot_id is None:
        raise ValueError("Block selection cutoff requires a pivot ID")
    # The legacy review independently validates the observer identity and flags.
    rows=observer_m1_review(output,prefix_rows=prefix_rows,htf_history=htf_history,
                           include_trigger_context=htf_history is not None)
    matches=[r for r in rows if r["record_id"]==record_id]
    if len(matches)!=1:raise ValueError("M1 candidate absent or ambiguous")
    core=matches[0]
    p=output["payload"]
    o,c=next((o,c) for o in p["observations"] if o["cadence"]==60 for c in o["candidate_geometry"] if c["record_id"]==record_id)
    minute=bound_minute_prefix(p,prefix_rows,o["completed_bars"])
    bars=[dict(timestamp=b.start,open=b.open,high=b.high,low=b.low,close=b.close) for b in minute]
    inv=structural(output=output,prefix_rows=prefix_rows,record_id=record_id)
    if (nq is None)!=(es is None):raise ValueError("Both SMT market prefixes required")
    if htf_history is None:
        direction="bullish" if c["identity"]["side"]==1 else "bearish"
        bias=bias_local(output=inv,bars=bars,direction=direction,daily=daily,nq=nq,es=es)
    else:
        bias=bias_history(output=output,prefix_rows=prefix_rows,record_id=record_id,htf_history=htf_history,daily=daily,nq=nq,es=es)
    pair=None;zone=None;over=None
    if liquidity_poi is not None:
        if set(liquidity_poi)!={"liquidity_id","poi_id"}:raise ValueError("Explicit liquidity/POI pair required")
        pair=compare(output=inv,**liquidity_poi)
    replay=None
    if block_pivot_id is not None:
        if block_selection_at is None:zone=block(output=inv,bars=bars,pivot_id=block_pivot_id)
        else:
            replay=block_at(output=inv,bars=bars,pivot_id=block_pivot_id,selection_at=block_selection_at)
            zone=replay["at_review"]
    if overlap_pair is not None:
        if set(overlap_pair)!={"first_id","second_id"}:raise ValueError("Explicit FVG pair required")
        over=overlap(output=inv,bars=bars,**overlap_pair)
    decisions=abstention(output=output,prefix_rows=prefix_rows,record_id=record_id,htf_history=htf_history,
                         context_packet=context_packet,plan=plan,selection=selection)
    # All optional declarations remain reviewer-supplied, never source conditions.
    identity=dict(record_id=record_id,observer_payload_sha256=output["payload_sha256"],cut=p["cut"],
                  prefix_sha256=p["prefix_sha256"],history_sha256=None if htf_history is None else htf_history["payload_sha256"])
    if core["observer_payload_sha256"]!=identity["observer_payload_sha256"] or core["decision_cut"]!=identity["cut"] or decisions["cut"]!=identity["cut"] or bias["payload"]["inventory_sha256"]!=inv["payload_sha256"]:
        raise ValueError("Integrated review identity mismatch")
    declaration=None
    if selection is not None:
        from fede_2026_m1_objective_risk_binding import review_objective_risk
        declaration=review_objective_risk(output=output,prefix_rows=prefix_rows,record_id=record_id,context_packet=context_packet,plan=plan,selection=selection,htf_history=htf_history)
        if declaration['objective_declaration_sha256']!=decisions['objective_declaration_sha256']:raise ValueError('Objective review identity mismatch')
    sections=dict(core=core,structure=inv,bias_htf_smt=bias,liquidity_poi=pair,block_geometry=zone,
                  opposing_fvg_overlap=over,abstention=decisions,objective_risk=declaration)
    if replay is not None:sections["block_selection_replay"]=replay
    sections=encode(sections)
    result=dict(format="fede_m1_integrated_review/v1",identity=identity,identity_sha256=digest(identity),
        sections=sections,section_sha256={k:digest(v) for k,v in sections.items()},
        missing_optional_geometry=[k for k,v in (("liquidity_poi",pair),("block_geometry",zone),("opposing_fvg_overlap",over)) if v is None],
        source_conditions=core["source_conditions"],status="abstain_or_review",source_model_certified=False,
        provider_authenticated=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    result=encode(result)
    return dict(**result,review_sha256=digest(result))

def verify(*,result,**inputs):
    if result!=review(**inputs):raise ValueError("Integrated packet reproduction mismatch")
    return True

def export(path,**inputs):
    from fede_local_journal_store import canonical
    from fede_local_journal_backup import write_new
    result=review(**inputs)
    write_new(path,canonical(result).encode("utf-8"))
    return result
