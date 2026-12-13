"""Bind explicit retrospective M1 selections to a replay-verified saved candidate.
No source inference, automatic ranking, order authorization, or alteration of old packets.
"""
from copy import deepcopy
from datetime import datetime
from fede_2026_bound_context_review import digest
from fede_2026_m1_objective_ladder import compare_declared_final
from fede_structure_liquidity_poi_tool import compare as compare_pair
from fede_live_observer_store import canonical
from fede_local_journal_backup import write_new

FLAGS=dict(execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
FIELDS={"row_hash","review_sha256","trigger","liquidity_id","poi_id","final_level_id","intermediate_level_id","reviewed_at","rationale"}
def clock(s):
    if not isinstance(s,str):raise ValueError("ISO timestamp required")
    t=datetime.fromisoformat(s)
    if t.utcoffset() is None:raise ValueError("Aware timestamp required")
    return t

def project(r,q):
    if set(q)!=FIELDS:raise ValueError("Exact retrospective selection required")
    if r["kind"]!="integrated_review" or r["row_hash"]!=q["row_hash"]:raise ValueError("Saved review identity mismatch")
    p=r["result"];s=p["sections"];c=s["core"];i=p["identity"];inv=s["structure"]
    if p["format"]!="fede_m1_integrated_review/v1" or p["review_sha256"]!=q["review_sha256"] or digest({k:v for k,v in p.items() if k!="review_sha256"})!=p["review_sha256"]:
        raise ValueError("Integrated review digest mismatch")
    if any(p[k] is not False for k in (*FLAGS,"source_model_certified")):raise ValueError("Unexpected source promotion")
    if p["section_sha256"]!={k:digest(v) for k,v in s.items()}:raise ValueError("Section identity mismatch")
    if inv["payload"]["record_id"]!=i["record_id"] or inv["payload"]["observer_payload_sha256"]!=i["observer_payload_sha256"] or inv["payload"]["cut"]!=i["cut"]:
        raise ValueError("Inventory candidate mismatch")
    if clock(q["reviewed_at"])<clock(i["cut"]):raise ValueError("Retrospective review cannot precede cutoff")
    if not isinstance(q["rationale"],str) or not 1<=len(q["rationale"].strip())<=4000:raise ValueError("Explicit rationale required")
    trigger=q["trigger"]
    if trigger not in ("first_wick_observed_at","first_strict_close_observed_at"):raise ValueError("Unknown trigger hypothesis")
    ladder=c["objective_ladders"][trigger]
    if ladder is None or ladder["record_id"]!=i["record_id"] or ladder["cut"]!=i["cut"]:raise ValueError("Trigger not at saved candidate cutoff")
    side=ladder["side"];cut=clock(i["cut"]);opening=clock(c["opening_liquidity"]["opening"])
    def get(rows,key,field="reference_id"):
        if key is None:return None
        found=[x for x in rows if x[field]==key]
        if len(found)!=1:raise ValueError("Selected reference absent or ambiguous: "+field)
        return found[0]
    l=get(inv["payload"]["liquidity"],q["liquidity_id"])
    z=get(inv["payload"]["poi"],q["poi_id"])
    f=get(ladder["levels"],q["final_level_id"],"level_id")
    m=get(ladder["levels"],q["intermediate_level_id"],"level_id")
    blockers=[];observations={}
    for k,v in (("liquidity",l),("poi",z),("final",f)):
        if v is None:blockers.append(k+"_not_declared")
    if l is not None:
        pen=l["penetration_at"];reclaim=l["reclaim_at"]
        observations["liquidity"]=dict(opposite_side=l["side"]==-side,available_at=l["available_at"],penetration_at=pen,reclaim_at=reclaim,
            preopening_reference=clock(l["available_at"])<=opening,
            opening_penetration=pen is not None and opening<clock(pen)<=cut,
            penetration_strictly_before_trigger=pen is not None and clock(pen)<cut)
        if l["side"]!=-side:blockers.append("liquidity_direction_mismatch")
        if pen is None or not opening<clock(pen)<=cut:blockers.append("opening_penetration_not_observed")
        elif clock(pen)==cut:blockers.append("liquidity_and_trigger_same_completed_minute")
        if reclaim is None:blockers.append("strict_reclaim_not_observed")
    if z is not None:
        contact=z["first_overlap_at"];invalid=z["first_minute_close_beyond_at"]
        observations["poi"]=dict(same_direction=z["side"]==side,timeframe=z["timeframe"],available_at=z["available_at"],
            first_contact_at=contact,first_minute_close_beyond_at=invalid,
            first_contact_before_trigger=contact is not None and clock(contact)<cut)
        if z["side"]!=side:blockers.append("poi_direction_mismatch")
        if contact is None or clock(contact)>=cut:blockers.append("poi_prior_contact_not_observed")
        if invalid is not None:blockers.append("poi_strict_close_beyond_observed")
    pair=None
    if l is not None and z is not None:
        pair=compare_pair(output=inv,liquidity_id=l["reference_id"],poi_id=z["reference_id"])
        if pair["contact_vs_penetration"]=="before":blockers.append("first_contact_precedes_penetration")
        elif pair["contact_vs_penetration"]=="same_completed_minute_order_unresolved":blockers.append("penetration_contact_order_unresolved")
    target=None
    if f is not None:
        target=compare_declared_final(ladder,f["level_id"])
        if not f["all_threshold_unobserved"]:blockers.append("final_reference_threshold_already_observed_or_mixed")
    if m is not None and (f is None or not 0<m["distance_ticks"]<f["distance_ticks"]):blockers.append("intermediate_not_between_close_and_final")
    prior=s["liquidity_poi"]
    if prior is not None and (q["liquidity_id"],q["poi_id"])!=(prior["liquidity"]["reference_id"],prior["poi"]["reference_id"]):blockers.append("selection_conflicts_with_saved_pair")
    econ=s["objective_risk"]
    if econ is not None:
        dec=econ["objective_declaration"];roles=dec["roles"]
        if dec["trigger"]!=trigger or roles["final"]["level_id"]!=q["final_level_id"] or (None if roles["intermediate"] is None else roles["intermediate"]["level_id"])!=q["intermediate_level_id"]:
            blockers.append("selection_conflicts_with_saved_economic_objective")
    a=s["abstention"]
    out=dict(format="fede_m1_retrospective_selection/v1",saved_row_hash=r["row_hash"],identity=deepcopy(i),
        selection=deepcopy(q),selection_observations=observations,liquidity_poi_comparison=pair,
        selected_final=f,selected_intermediate=m,objective_comparison=target,
        saved_economic_declaration_sha256=None if econ is None else econ["objective_declaration_sha256"],
        selection_diagnostics=blockers,diagnostics_not_source_vetoes=True,
        source_conditions=deepcopy(p["source_conditions"]),original_missing_declarations=deepcopy(a["missing_declarations"]),
        original_geometry_diagnostics=deepcopy(a["geometry_diagnostics"]),original_reported_review_blockers=deepcopy(a["reported_review_blockers"]),
        decision_time_declarations_changed=False,source_selection_certified=False,source_model_certified=False,
        account_authenticated=False,provider_authenticated=False,**FLAGS)
    return dict(out,selection_review_sha256=digest(out))

def from_store(store,q):
    rows=store.history()
    matches=[r for r in rows if r["row_hash"]==q.get("row_hash") and r["kind"]=="integrated_review"]
    if len(matches)!=1:raise ValueError("Unknown saved integrated review")
    r=matches[0];raw=r["input"]
    related=[x for x in rows if x["kind"]=="integrated_review" and all(x["input"].get(k)==raw[k] for k in ("observer_seq","observer_row_hash","record_id"))]
    if related[-1]["row_hash"]!=r["row_hash"]:raise ValueError("Superseded integrated review")
    return project(r,q)

def export(store,q,path):
    r=from_store(store,q);write_new(path,canonical(r).encode("utf-8"));return r
