"""Expanded current-session POI review; distinct reference namespace, no substitution."""
from datetime import datetime
from fede_m1_selected_poi464 import review as local_review,FLAGS
from fede_2026_model_review_contract import bound_minute_prefix,validate_htf_history
from fede_structure_liquidity_poi_tool import inventory,clock
from fede_m1_poi_contact_episodes462 import episodes
from fede_m1_poi_reaction_clock463 import episode,relation
from fede_2026_bound_context_review import digest
from fede_live_observer_store import canonical
from fede_local_journal_backup import write_new
def review(row,q,*,output,prefix_rows,history):
    if set(q)!={"selection","expanded_liquidity_id","expanded_poi_id"}:raise ValueError("Exact expanded selection required")
    a=local_review(row,q["selection"],output=output,prefix_rows=prefix_rows)
    p=output["payload"];r=row["result"];h=r["identity"]["history_sha256"]
    if history is None or h is None or history.get("payload_sha256")!=h:raise ValueError("Saved bound history required")
    ob=next(o for o in p["observations"] if o["cadence"]==60 and any(c["record_id"]==r["identity"]["record_id"] for c in o["candidate_geometry"]))
    minute=bound_minute_prefix(p,prefix_rows,ob["completed_bars"])
    cut=clock(datetime.fromisoformat(r["identity"]["cut"]));origin=minute[0].start
    parts,_=validate_htf_history(history,config_sha256=p["config_sha256"],input_kind=p["input_kind"],
        feed_id=prefix_rows[0]["feed_id"],contract=prefix_rows[0]["contract"],origin=origin,cut=cut)
    bars=parts[-1]+[dict(timestamp=b.start,open=b.open,high=b.high,low=b.low,close=b.close) for b in minute]
    v=inventory(bars=bars,cut=cut)["payload"];old=r["sections"]["structure"]["payload"]
    opening=clock(datetime.fromisoformat(r["sections"]["core"]["opening_liquidity"]["opening"]))
    gap=dict(available_at=a["gap_available_at"])
    def pick(rows,id):
        if id is None:return None
        xs=[x for x in rows if x["reference_id"]==id]
        if len(xs)!=1:raise ValueError("Expanded reference absent")
        return xs[0]
    l=pick(v["liquidity"],q["expanded_liquidity_id"]);z=pick(v["poi"],q["expanded_poi_id"])
    def correspondence(kind,local_id,expanded):
        if local_id is None:return "local_reference_not_declared"
        if expanded is None:return "expanded_reference_not_declared"
        return "same_exact_reference_id" if local_id==expanded["reference_id"] else "different_reference_id"
    rows=[]
    if z is not None:
        for e in episodes(bars,z,bars[0]["timestamp"],opening,cut):
            if e["opening_relation"]=="preopening_only":continue
            ep=episode(z,e,gap,cut.isoformat())
            ep.update(opening_relation=e["opening_relation"],prior_strict_close=e["previous_strict_close"],
                sweep_vs_contact=relation(None if l is None else l["penetration_at"],ep["contact"]),
                reclaim_vs_reaction=relation(None if l is None else l["reclaim_at"],ep["reaction_close"]))
            rows.append(ep)
    side=r["sections"]["core"]["objective_ladders"][q["selection"]["trigger"]]["side"]
    # Inventory catalog contains identifiers and clocks, not prices; explicit reviewer selection only.
    pois=[dict(reference_id=x["reference_id"],timeframe=x["timeframe"],bar_start=x["bar_start"],available_at=x["available_at"],
        first_overlap_at=x["first_overlap_at"],first_minute_close_beyond_at=x["first_minute_close_beyond_at"],
        first_native_close_beyond_at=x["first_native_close_beyond_at"],local_exact_id=any(y["reference_id"]==x["reference_id"] for y in old["poi"]))
        for x in v["poi"] if x["side"]==side and x["timeframe"]>=5 and x["first_overlap_at"] is not None]
    levels=[dict(reference_id=x["reference_id"],timeframe=x["timeframe"],bar_start=x["bar_start"],available_at=x["available_at"],
        penetration_at=x["penetration_at"],reclaim_at=x["reclaim_at"],local_exact_id=any(y["reference_id"]==x["reference_id"] for y in old["liquidity"]))
        for x in v["liquidity"] if x["side"]==-side and x["penetration_at"] is not None]
    notes=[]
    if l is not None and l["side"]!=-side:notes.append("expanded_liquidity_direction_mismatch")
    if z is not None and z["side"]!=side:notes.append("expanded_poi_direction_mismatch")
    out=dict(format="fede_m1_expanded_poi/v1",local_review=a,history_sha256=h,expanded_prefix_sha256=v["prefix_sha256"],
        expanded_origin=v["origin"],expanded_minutes=len(bars),prepended_minutes=len(parts[-1]),
        prior_sessions_used_for_zone_geometry=False,scope="bound_current_session_only",
        expanded_liquidity_id=q["expanded_liquidity_id"],expanded_poi_id=q["expanded_poi_id"],
        liquidity_correspondence=correspondence("liquidity",a["selected_liquidity_id"],l),
        poi_correspondence=correspondence("poi",a["selected_poi_id"],z),
        expanded_episodes=rows if z is not None else None,poi_catalog=pois,liquidity_catalog=levels,
        expanded_diagnostics=notes,local_selection_changed=False,source_selection_certified=False,provider_authenticated=False,**FLAGS)
    return dict(out,review_sha256=digest(out))
def from_store(store,q):
    from fede_m1_evidence_store import strict_json,restore
    with store.transaction():
        rows=store._history();m=[r for r in rows if r["kind"]=="integrated_review" and r["row_hash"]==q.get("selection",{}).get("row_hash")]
        if len(m)!=1:raise ValueError("Unknown saved integrated review")
        row=m[0];raw=row["input"]
        related=[r for r in rows if r["kind"]=="integrated_review" and all(r["input"].get(k)==raw[k] for k in ("observer_seq","observer_row_hash","record_id"))]
        if related[-1]["row_hash"]!=row["row_hash"]:raise ValueError("Superseded integrated review")
        seq=raw["observer_seq"];parent=store.observer.db.execute("SELECT output,row_hash FROM observer_events WHERE seq=?",(seq,)).fetchone()
        if parent is None or parent[1]!=raw["observer_row_hash"]:raise ValueError("Observer anchor mismatch")
        return review(row,q,output=strict_json(parent[0]),prefix_rows=store.observer.observer.rows[:seq],history=restore(raw.get("htf_history")))
def export(store,q,path):
    r=from_store(store,q);write_new(path,canonical(r).encode("utf-8"));return r
