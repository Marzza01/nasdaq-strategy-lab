"""Causal stop-reference inventory for M1; no selected source rule."""
from datetime import datetime,timedelta
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import (bound_minute_prefix,m1_ifvg_chronology,
    opening_liquidity_geometry,opening_poi_geometry)
from fede_2026_position_management_review import utc
from fede_day17_19_execution_review import ticks

MIN=timedelta(minutes=1)

def inventory(*,bars,cut,candidate):
    from fede_historical_geometry import events
    from fede_historical_context import liquidity,zones
    i=candidate["identity"];side=i["side"];idx=i["gap_index"]
    if type(side) is not int or side not in (-1,1) or digest(i)!=candidate["record_id"] or utc(datetime.fromisoformat(i["cut"]))!=cut:
        raise ValueError("Stop candidate identity mismatch")
    chronology=m1_ifvg_chronology(bars=bars,cut=cut,candidate=candidate)
    ev=events(bars,60);refs=liquidity(bars,ev)
    opening=opening_liquidity_geometry(cut=cut,completed_bars=len(bars),side=side,
        context={"liquidity_refs":refs},gap_index=idx)
    poi=opening_poi_geometry(bars=bars,cut=cut,side=side,opening_refs=opening)
    adverse=lambda b:b.low if side==1 else b.high
    extreme=lambda bs:min(map(adverse,bs)) if side==1 else max(map(adverse,bs))
    rows=[]
    def add(kind,price,available,provenance):
        if available>cut:raise ValueError("Future stop reference")
        r=dict(kind=kind,price_ticks=ticks(price),available_at=available.isoformat(),provenance=provenance)
        r["reference_id"]=digest(dict(record_id=candidate["record_id"],cut=cut.isoformat(),side=side,reference=r))
        rows.append(r)
    gap=candidate["gap"]
    add("ifvg_adverse_boundary",gap["lower"] if side==1 else gap["upper"],bars[idx].start+MIN,dict(gap_index=idx))
    add("ifvg_formation_extreme",adverse(bars[idx]),bars[idx].start+MIN,dict(gap_index=idx))
    add("ifvg_triplet_extreme",extreme(bars[idx-2:idx+1]),bars[idx].start+MIN,dict(gap_index=idx))
    for key in ("first_wick_observed_at","first_strict_close_observed_at"):
        if chronology[key] is None:continue
        t=utc(datetime.fromisoformat(chronology[key]))
        j=next(j for j,b in enumerate(bars) if b.start+MIN==t)
        add(key+"_bar_extreme",adverse(bars[j]),t,dict(bar_index=j))
    for r in refs:
        if r["side"]!=-side:continue
        add("confirmed_adverse_pivot",r["price"],bars[r["confirmed"]].start+MIN,
            dict(reference_index=r["ref"],pivot_width=r["width"],penetrated_by_cut=r["penetration"] is not None))
    start=utc(datetime.fromisoformat(opening["opening"]))
    segment=[b for b in bars if b.start>=start]
    if segment:add("opening_to_cut_extreme",extreme(segment),cut,dict(start=start.isoformat(),end=cut.isoformat()))
    zone_lookup={(z["tf"],(bars[z["formed"]].start+MIN).isoformat()):z for z in zones(bars,60,(5,15,30)) if z["side"]==side}
    for z in poi["zones"]:
        if not z["valid_at_opening_contact"]:continue
        raw=zone_lookup[(z["timeframe_minutes"],z["formation_available_at"])]
        known=utc(datetime.fromisoformat(z["opening_contact_bar"]))+MIN
        for edge in ("lower","upper"):
            add("poi_"+edge,raw[edge],known,dict(timeframe_minutes=raw["tf"],
                formed_at=z["formation_available_at"],contact_bar=z["opening_contact_bar"],
                invalidated_by_cut=z["invalidated_by_cut"]))
    return dict(record_id=candidate["record_id"],cut=cut.isoformat(),side=side,references=rows,
        source_stop_selected=None,source_buffer_selected=None,source_stop_rule_confirmed=False,
        execution_authorized=False)

def from_observer(*,output,prefix_rows,record_id):
    p=output["payload"]
    if digest(p)!=output["payload_sha256"]:raise ValueError("Stop observer integrity mismatch")
    matches=[(o,c) for o in p["observations"] if o["cadence"]==60
             for c in o["candidate_geometry"] if c["record_id"]==record_id]
    if len(matches)!=1:raise ValueError("Stop candidate unavailable")
    o,c=matches[0]
    return inventory(bars=bound_minute_prefix(p,prefix_rows,o["completed_bars"]),
        cut=utc(datetime.fromisoformat(p["cut"])),candidate=c)

def bind_stop(inv,*,reference_id,buffer_ticks,entry_ticks,stop_ticks):
    if type(buffer_ticks) is not int or buffer_ticks<0:raise ValueError("Nonnegative integer stop buffer required")
    matches=[r for r in inv["references"] if r["reference_id"]==reference_id]
    if len(matches)!=1:raise ValueError("Stop reference absent from candidate")
    r=matches[0];side=inv["side"]
    expected=r["price_ticks"]-side*buffer_ticks
    if expected!=stop_ticks or expected<=0 or side*(entry_ticks-expected)<=0:
        raise ValueError("Declared stop does not match structural reference and buffer")
    return dict(reference=r,buffer_ticks=buffer_ticks,price_ticks=expected,
        risk_distance_ticks=side*(entry_ticks-expected),inventory_sha256=digest(inv),
        source_stop_rule_confirmed=False,source_buffer_rule_confirmed=False)
