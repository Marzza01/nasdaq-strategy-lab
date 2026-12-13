"""Read-only M1 selected-POI chronology bound to a replay-verified dossier."""
from datetime import datetime
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import bound_minute_prefix
from fede_structure_liquidity_poi_tool import inventory,clock
from fede_m1_poi_contact_episodes462 import episodes
from fede_m1_poi_reaction_clock463 import episode,relation
from fede_m1_selection433 import project
from fede_live_observer_store import canonical
from fede_local_journal_backup import write_new
FLAGS=dict(source_model_certified=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)

def review(row,q,*,output,prefix_rows):
    selected=project(row,q)
    r=row["result"];s=r["sections"];core=s["core"];p=output["payload"]
    if digest(p)!=output["payload_sha256"] or output["payload_sha256"]!=r["identity"]["observer_payload_sha256"] or p["prefix_sha256"]!=r["identity"]["prefix_sha256"]:
        raise ValueError("Observer identity mismatch")
    ob=[o for o in p["observations"] if o["cadence"]==60 and any(c["record_id"]==r["identity"]["record_id"] for c in o["candidate_geometry"])]
    if len(ob)!=1:raise ValueError("Candidate anchor mismatch")
    minute=bound_minute_prefix(p,prefix_rows,ob[0]["completed_bars"])
    bars=[dict(timestamp=b.start,open=b.open,high=b.high,low=b.low,close=b.close) for b in minute]
    cut=clock(datetime.fromisoformat(r["identity"]["cut"]));origin=clock(bars[0]["timestamp"])
    opening=clock(datetime.fromisoformat(core["opening_liquidity"]["opening"]))
    v=inventory(bars=bars,cut=cut)["payload"]
    old=s["structure"]["payload"]
    if v["prefix_sha256"]!=old["prefix_sha256"] or v["poi"]!=old["poi"] or v["liquidity"]!=old["liquidity"]:raise ValueError("Reconstructed inventory mismatch")
    l=next((x for x in v["liquidity"] if x["reference_id"]==q["liquidity_id"]),None)
    z=next((x for x in v["poi"] if x["reference_id"]==q["poi_id"]),None)
    chronology=core["ifvg_chronology"];gap=dict(available_at=chronology["formation_available_at"])
    if datetime.fromisoformat(chronology[q["trigger"]])!=cut:raise ValueError("Trigger cutoff mismatch")
    rows=[];pre=0
    if z is not None:
        for e in episodes(bars,z,origin,opening,cut):
            if e["opening_relation"]=="preopening_only":pre+=1;continue
            ep=episode(z,e,gap,cut.isoformat())
            ep.update(opening_relation=e["opening_relation"],prior_strict_close=e["previous_strict_close"],
                prior_strict_wick=e["previous_strict_wick"],sweep_vs_contact=relation(None if l is None else l["penetration_at"],ep["contact"]),
                reclaim_vs_reaction=relation(None if l is None else l["reclaim_at"],ep["reaction_close"]))
            rows.append(ep)
    out=dict(format="fede_m1_selected_poi_chronology/v1",saved_row_hash=row["row_hash"],parent_selection_sha256=selected["selection_review_sha256"],
        identity=r["identity"],prefix_sha256=v["prefix_sha256"],scope="observer_completed_local_prefix_only",
        selected_poi_id=q["poi_id"],selected_liquidity_id=q["liquidity_id"],selected_final_level_id=q["final_level_id"],
        selected_trigger=q["trigger"],gap_available_at=gap["available_at"],preopening_episode_count=pre if z is not None else None,
        episodes=rows if z is not None else None,selection_diagnostics=selected["selection_diagnostics"],
        source_conditions=selected["source_conditions"],source_reaction_certified=False,source_native_invalidation_certified=False,
        expanded_htf_history_not_used_for_episode_geometry=True,decisions_unchanged=True,**FLAGS)
    return dict(out,review_sha256=digest(out))

def from_store(store,q):
    # Same lock order and replay checks as the evidence store; no writes.
    from fede_m1_evidence_store import strict_json
    with store.transaction():
        rows=store._history()
        m=[r for r in rows if r["kind"]=="integrated_review" and r["row_hash"]==q.get("row_hash")]
        if len(m)!=1:raise ValueError("Unknown saved integrated review")
        row=m[0];raw=row["input"]
        related=[r for r in rows if r["kind"]=="integrated_review" and all(r["input"].get(k)==raw[k] for k in ("observer_seq","observer_row_hash","record_id"))]
        if related[-1]["row_hash"]!=row["row_hash"]:raise ValueError("Superseded integrated review")
        seq=raw["observer_seq"]
        parent=store.observer.db.execute("SELECT output,row_hash FROM observer_events WHERE seq=?",(seq,)).fetchone()
        if parent is None or parent[1]!=raw["observer_row_hash"]:raise ValueError("Observer anchor mismatch")
        return review(row,q,output=strict_json(parent[0]),prefix_rows=store.observer.observer.rows[:seq])

def export(store,q,path):
    r=from_store(store,q);write_new(path,canonical(r).encode("utf-8"));return r
