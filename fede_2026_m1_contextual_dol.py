"""Independent contextual DOL hypotheses from bound HTF point/zone geometry."""
from datetime import datetime
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import bound_minute_prefix,htf_context_geometry,m1_ifvg_chronology
from fede_2026_m1_htf_objectives import trigger_snapshot
from fede_2026_m1_objective_ladder import TRIGGERS
from fede_2026_position_management_review import utc
from fede_day17_19_execution_review import ticks

def from_observer(*,output,prefix_rows,record_id,htf_history,trigger):
    if htf_history is None:raise ValueError("Contextual DOL requires bound history")
    if trigger not in TRIGGERS:raise ValueError("Unknown DOL trigger")
    p=output["payload"]
    if digest(p)!=output["payload_sha256"]:raise ValueError("DOL observer integrity mismatch")
    matches=[(o,c) for o in p["observations"] if o["cadence"]==60
             for c in o["candidate_geometry"] if c["record_id"]==record_id]
    if len(matches)!=1:raise ValueError("DOL candidate unavailable")
    o,c=matches[0];i=c["identity"];cut=utc(datetime.fromisoformat(p["cut"]))
    if digest(i)!=record_id or i["cut"]!=p["cut"] or i["config_sha256"]!=p["config_sha256"] or i["cadence"]!=60:
        raise ValueError("DOL candidate identity mismatch")
    bars=bound_minute_prefix(p,prefix_rows,o["completed_bars"])
    chrono=m1_ifvg_chronology(bars=bars,cut=cut,candidate=c)
    t=chrono[trigger]
    if t is None or utc(datetime.fromisoformat(t))!=cut:
        raise ValueError("DOL declaration requires current trigger")
    h=htf_context_geometry(payload=p,minute_prefix=bars,prefix_rows=prefix_rows,
        history=htf_history,include_objectives=True)
    history_hash=h["history_sha256"];known=htf_history["payload"]["available_at"]
    close=bars[-1].close;refs=[]
    for direction in (-1,1):
        s=trigger_snapshot(h["objective_inventory"],direction,known,trigger=cut,completed_close=close)
        if s["status"]!="completed_bar_geometry_only":raise ValueError("DOL history unavailable")
        for x in s["point_references"]:
            px=ticks(close)+direction*x["distance_ticks"]
            refs.append(dict(kind="swing",direction=direction,lower_ticks=px,upper_ticks=px,
                geometry=x))
        for z in s["forward_zone_references"]:
            refs.append(dict(kind="fvg_zone",direction=direction,lower_ticks=ticks(z["lower"]),
                upper_ticks=ticks(z["upper"]),geometry=z))
    identity=dict(record_id=record_id,observer_payload_sha256=output["payload_sha256"],
        history_sha256=history_hash,trigger=trigger,cut=cut.isoformat())
    for r in refs:r["reference_id"]=digest(dict(identity=identity,reference=r))
    if len({r["reference_id"] for r in refs})!=len(refs):raise ValueError("Duplicate DOL references")
    return dict(**identity,local_direction=i["side"],completed_close_ticks=ticks(close),
        references=refs,timeframes=[15,60,240],strictly_forward_in_context_direction=True,
        daily_weekly_references_included=False,intersecting_zones_included=False,
        gap_far_boundary_is_original_gap_fill_comparator=True,
        coverage_absence_not_proof_unreached=True,source_scope="definitive_2026_research",
        source_internal_external_classification=None,source_dol_selected=None,
        provider_authenticated=False,execution_authorized=False)

def bind(inv,reference_id,*,final_reference_ticks,tp_ticks):
    refs=[r for r in inv["references"] if r["reference_id"]==reference_id]
    if len(refs)!=1:raise ValueError("Contextual DOL reference absent from bound inventory")
    r=refs[0];lo,hi,d=r["lower_ticks"],r["upper_ticks"],r["direction"]
    def relation(px):
        if lo<=px<=hi:return "within_contextual_reference"
        return "before_contextual_reference" if d*(px-(lo if d==1 else hi))<0 else "beyond_contextual_reference"
    return dict(reference=r,inventory_sha256=digest(inv),history_sha256=inv["history_sha256"],
        context_and_local_direction_match=d==inv["local_direction"],
        final_reference_relation=relation(final_reference_ticks),tp_relation=relation(tp_ticks),
        source_scope=inv["source_scope"],source_internal_external_classification=None,
        source_dol_selected=False,source_local_target_before_dol_required=None,
        source_reach_definition_confirmed=False,execution_authorized=False)
