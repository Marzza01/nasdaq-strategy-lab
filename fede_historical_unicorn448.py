"""Historical Unicorn explicit two-minute IFVG confirmation, using completed buckets.
Legacy one-minute projection unchanged; no source selector or automatic trade.
"""
from pathlib import Path
from datetime import datetime
from fede_structure_liquidity_poi_tool import inventory,clock,MIN
from fede_historical_unicorn447 import documentary,fixture as old_fixture,review as old_review
from fede_historical_turtle_soup445 import review as turtle
from fede_historical_turtle_soup444 import FLAGS
from fede_block_geometry_tool import selected
from fede_2026_bound_context_review import digest
from fede_local_journal_store import canonical
from fede_local_journal_backup import write_new
from fede_day17_19_execution_review import ticks
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_historical_unicorn_section448_2026-12-12.json"
def review(*,turtle_request,fvg_id,trigger_2m_id):
    if turtle_request.get("trigger_id") is not None:raise ValueError("Do not combine legacy and explicit two-minute trigger")
    q=turtle_request;bars=q["bars"];cut=clock(q["cut"]);origin=clock(bars[0]["timestamp"])
    if origin.minute%2:raise ValueError("Even-minute UTC anchor required")
    base=old_review(turtle_request=q,fvg_id=fvg_id);t=turtle(**q)
    inv=inventory(bars=bars,cut=cut,timeframes=(2,),widths=(1,2))
    p=inv["payload"];z=selected(p["poi"],trigger_2m_id)
    if z["side"]!=-q["side"]:raise ValueError("Opposing two-minute FVG required")
    # Distinguish minute observations from the first completed native close.
    native=z["first_native_close_beyond_at"];minute=z["first_minute_close_beyond_at"]
    for b in bars:
        for k in ("open","high","low","close"):ticks(b[k])
    if native is not None and (datetime.fromisoformat(native)-origin)%(2*MIN):raise ValueError("Native clock mismatch")
    def rel(a,b):
        return "unobserved" if a is None or b is None else "before" if a<b else "after" if a>b else "same_completed_minute"
    joint=base["first_intersection_contact"];favorable=base["first_favorable_close_outside_overlap"]
    diagnostic=[v for v in base["diagnostics"] if v!="ifvg_close_not_strictly_after_joint_contact"]
    if native is None:diagnostic.append("two_minute_native_close_unobserved")
    if rel(native,joint)!="after":diagnostic.append("two_minute_native_close_not_strictly_after_joint_contact")
    if rel(native,t["poi"]["first_contact_at_or_after_sweep"])!="after":diagnostic.append("two_minute_native_close_not_strictly_after_poi_contact")
    out=dict(format="fede_historical_unicorn_review/v2",cut=cut.isoformat(),prefix_sha256=p["prefix_sha256"],
        base_review_without_trigger=base,base_review_sha256=base["review_sha256"],
        native_trigger_inventory_sha256=inv["payload_sha256"],
        trigger=dict(reference_id=trigger_2m_id,timeframe=2,available_at=z["available_at"],
            first_wick=z["first_wick_beyond_at"],first_minute_close=minute,first_native_close=native,
            native_close_vs_joint_contact=rel(native,joint),native_close_vs_favorable_close=rel(native,favorable),
            native_close_vs_sweep=rel(native,t["external"]["first_strict_sweep"]),
            native_close_vs_reclaim=rel(native,t["external"]["first_strict_reclaim"]),
            native_close_vs_poi_contact=rel(native,t["poi"]["first_contact_at_or_after_sweep"])),
        complete_two_minute_bars=len(bars)//2,trailing_minute_excluded_from_native_structure=bool(len(bars)%2),
        native_anchor=origin.isoformat(),diagnostics=diagnostic,diagnostics_not_source_vetoes=True,
        trigger_two_minute_supported=True,source_trigger_rule_certified=False,source_model_certified=False,
        provider_authenticated=False,intrabar_order_resolved=False,**FLAGS)
    return dict(out,review_sha256=digest(out))
def fixture():
    q=old_fixture();t=dict(q["turtle_request"],trigger_id=None)
    p=inventory(bars=t["bars"],cut=t["cut"],timeframes=(2,))["payload"]
    g=next(z for z in p["poi"] if z["side"]==-t["side"] and z["bar_start"]==(t["bars"][0]["timestamp"]+182*MIN).isoformat())
    return dict(turtle_request=t,fvg_id=q["fvg_id"],trigger_2m_id=g["reference_id"])
def historical():
    from fede_shared_session437 import market
    from fede_october_native_data414 import SAMPLE_SHA
    _,minute,_=market()
    p=inventory(bars=minute,cut=minute[-1]["timestamp"]+MIN,timeframes=(2,))["payload"]
    gaps=p["poi"]
    return dict(tick_sha256=SAMPLE_SHA,minutes=len(minute),complete_two_minute_bars=len(minute)//2,
        fvg_count=len(gaps),minute_close_count=sum(z["first_minute_close_beyond_at"] is not None for z in gaps),
        native_close_count=sum(z["first_native_close_beyond_at"] is not None for z in gaps),
        minute_before_native_count=sum(z["first_minute_close_beyond_at"] is not None and z["first_native_close_beyond_at"] is not None and z["first_minute_close_beyond_at"]<z["first_native_close_beyond_at"] for z in gaps),
        minute_close_only_count=sum(z["first_minute_close_beyond_at"] is not None and z["first_native_close_beyond_at"] is None for z in gaps),
        prior_sample_exposed=True,independent_holdout=False,raw_prices_published=False,source_case=False)
def build():
    return dict(section=448,source=documentary(),synthetic=review(**fixture()),market_geometry=historical(),source_model_certified=False,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,canonical(r).encode("utf-8"))
    print("TRIGGER",r["synthetic"]["trigger"],"MARKET",r["market_geometry"],"SHA",digest(r),flush=True)
