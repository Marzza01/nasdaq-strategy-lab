"""Source-bounded liquidity failure comparison, not a certified M1 selector."""
from datetime import datetime
from pathlib import Path
from fede_block_geometry_tool import checked,selected
from fede_structure_liquidity_poi_tool import MIN,from_observer
from fede_2026_model_review_contract import bound_minute_prefix,m1_ifvg_chronology
from fede_2026_bound_context_review import digest
from fede_2026_asia_pm_candidates import aggregate
from fede_2026_source_schedule import review_source_schedule,SOURCE_WINDOWS,NY

SOURCE=dict(video_id="IzV6U0RjU7k",caption_sha256="d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e",
    liquidity_definition_seconds=[830,875],m1_example_seconds=[1160,1191],
    scope="general_liquidity_definition_in_retracement_example_and_separate_M1_opening_example",
    evidence_kind="original_automatic_caption_track_reopened",
    source_symmetric_high_rule_confirmed=False,source_exact_candle_timeframe_confirmed=False,
    source_equality_rule_confirmed=False,source_delayed_reclaim_equivalence_confirmed=False)

def observe(bars,*,price,side,available,tf=1):
    """First observed range intersection with strict penetration; preserve equality and gaps."""
    if side not in (-1,1) or tf<1 or not 0<=available<=len(bars) or available%tf:raise ValueError("Invalid reference")
    n=len(bars)//tf*tf
    agg=aggregate(bars[:n],tf) if n else []
    first=None;later=None;unintersected=False;touch=None
    for i,b in enumerate(agg):
        if i*tf<available:continue
        hi,lo,close=b["high"],b["low"],b["close"]
        end=(i+1)*tf
        intersects=lo<=price<=hi
        beyond=side*((hi if side==1 else lo)-price)>0
        if first is None:
            if intersects and touch is None:touch=end
            if beyond and not intersects:unintersected=True
            if beyond and intersects:
                delta=side*(close-price)
                state="strict_inside_close" if delta<0 else "equal_close" if delta==0 else "outside_close"
                first=dict(end=end,close=close,state=state,prior_nonintersecting_breach=unintersected,
                    opening_outside=side*(b["open"]-price)>0)
        elif later is None and first["state"]=="outside_close" and side*(close-price)<0:later=end
    return dict(first_penetration=first,first_touch_end=touch,later_strict_inside_close_end=later,
        nonintersecting_breach_before_first=unintersected,
        comparison_state="no_intersecting_penetration" if first is None else first["state"],
        source_failure_concept_compatible=None if first is None else first["state"] in ("strict_inside_close","equal_close"),
        intrabar_order_known=False,source_classification=None)

def review(*,output,prefix_rows,record_id,pivot_id):
    inv=from_observer(output=output,prefix_rows=prefix_rows,record_id=record_id)
    p=output["payload"]
    o,c=next((o,c) for o in p["observations"] if o["cadence"]==60 for c in o["candidate_geometry"] if c["record_id"]==record_id)
    minute=bound_minute_prefix(p,prefix_rows,o["completed_bars"])
    cut=datetime.fromisoformat(p["cut"])
    chrono=m1_ifvg_chronology(bars=minute,cut=cut,candidate=c)
    bars=[dict(timestamp=b.start,open=b.open,high=b.high,low=b.low,close=b.close) for b in minute]
    _,origin,data=checked(inv,bars)
    r=selected(inv["payload"]["liquidity"],pivot_id)
    if r["side"]!=-c["identity"]["side"]:raise ValueError("Reference not opposite candidate geometry")
    available=(datetime.fromisoformat(r["available_at"])-origin)//MIN
    schedule=review_source_schedule(cut)
    opening=datetime.combine(cut.astimezone(NY).date(),SOURCE_WINDOWS[schedule["source_window"]][0],tzinfo=NY)
    results={}
    for name in ("first_wick_observed_at","first_strict_close_observed_at"):
        t=chrono[name]
        if t is None:results[name]=None;continue
        end=(datetime.fromisoformat(t)-origin)//MIN
        if end<available:
            results[name]=dict(status="reference_not_available_at_trigger");continue
        out={}
        for key,tf in (("minute_close",1),("reference_timeframe_close",r["timeframe"])):
            z=observe(data[:end],price=r["price"],side=r["side"],available=available,tf=tf)
            first=z["first_penetration"]
            if first is not None:
                stamp=origin+first["end"]*MIN
                z["first_penetration_available_at"]=stamp.isoformat()
                z["penetration_bar_start_at_or_after_open"]=stamp-tf*MIN>=opening
                z["penetration_relation_to_trigger"]="prior_completed_bar" if stamp<datetime.fromisoformat(t) else "same_cut_order_unresolved"
            out[key]=z
        results[name]=dict(status="comparison_only",cut=t,comparisons=out)
    body=dict(format="fede_m1_liquidity_source_boundary/v1",record_id=record_id,inventory_sha256=inv["payload_sha256"],
        source=SOURCE,reference=r,trigger_snapshots=results,source_reference_selected=None,source_m1_liquidity_rule_certified=False,
        source_rejection=None,source_trigger_selected=None,execution_authorized=False)
    return dict(body,review_sha256=digest(body))

def verify_source(path):
    """Reopen local caption bytes; do not embed raw captions in the repository."""
    from hashlib import sha256
    from fede_ifvg_version_scope import cues,window
    raw=Path(path).read_bytes()
    if sha256(raw).hexdigest()!=SOURCE["caption_sha256"]:raise ValueError("Caption identity mismatch")
    track=cues(raw)
    for key,terms in (("liquidity_definition_seconds",("falla en el","desplazamiento por debajo de un","no cerr","debajo de este punto")),("m1_example_seconds",("manipula este m","nico fair value gap","apenas cierra"))):
        if not all(t in window(track,*SOURCE[key]) for t in terms):raise ValueError("Source anchor missing")
    return dict(source=SOURCE,anchors_reopened=True)
