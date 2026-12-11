"""Within-session HTF objective geometry; no source ranking or execution."""
from datetime import timedelta
from bisect import bisect_left
from fede_2026_expanded_htf_context import buckets,TFS
from fede_2026_ifvg import detect_fvgs
MIN=timedelta(minutes=1)

def inventory(parts,cut,anchors,*,include_all=False):
    if not parts or any(not p for p in parts) or cut.utcoffset() is None:
        raise ValueError("Invalid objective coverage")
    rows=[b for p in parts for b in p]
    times=[b["timestamp"] for b in rows]
    if times[-1]+MIN!=cut or any(a>=b for a,b in zip(times,times[1:])):
        raise ValueError("Invalid objective cutoff or chronology")
    for p in parts:
        if any(b["timestamp"]!=p[0]["timestamp"]+i*MIN for i,b in enumerate(p)):
            raise ValueError("Incomplete objective session")
    if not anchors or len(set(anchors))!=len(anchors) or any(a not in ("session18","civil00") for a in anchors):
        raise ValueError("Invalid objective anchors")
    current=rows[-1]["close"];blocks=[]
    for j in range(0,len(rows),120):
        q=rows[j:j+120]
        blocks.append((min(b["low"] for b in q),max(b["high"] for b in q)))
    seams=[times[j] for j in range(1,len(times)) if times[j]-times[j-1]!=MIN]
    def first(available,lo,hi,kind,side):
        start=bisect_left(times,available)
        for k in range(start//120,len(blocks)):
            mn,mx=blocks[k]
            if kind=="overlap" and (mx<lo or mn>hi):continue
            if kind=="threshold" and (mx<hi if side==1 else mn>lo):continue
            if kind=="strict" and (mx<=hi if side==1 else mn>=lo):continue
            for b in rows[max(start,k*120):min(len(rows),(k+1)*120)]:
                hit=(b["low"]<=hi and b["high"]>=lo) if kind=="overlap" else (
                    side*((b["high"] if side==1 else b["low"])-(hi if side==1 else lo)) >=0 if kind=="threshold"
                    else side*((b["high"] if side==1 else b["low"])-(hi if side==1 else lo))>0)
                if hit:return (b["timestamp"]+MIN).isoformat()
        return None
    points=[];zones=[]
    for tf in TFS:
        for anchor in anchors:
            for p in parts:
                bars=buckets(p,tf,anchor)
                for width in (1,2):
                    for j in range(width,len(bars)-width):
                        b=bars[j];neighbors=bars[j-width:j]+bars[j+1:j+width+1]
                        available=bars[j+width]["timestamp"]+tf*MIN
                        for side,field in ((1,"high"),(-1,"low")):
                            price=b[field]
                            if (not include_all and side*(price-current)<=0) or not all(side*(price-x[field])>0 for x in neighbors):continue
                            threshold=first(available,price,price,"threshold",side)
                            points.append(dict(timeframe_minutes=tf,anchor=anchor,pivot_width=width,side=side,
                                reference_bar_start=b["timestamp"].isoformat(),available_at=available.isoformat(),
                                distance_ticks=round(side*(price-current)*4),price=price,
                                first_directional_threshold_at=threshold,
                                first_range_overlap_at=first(available,price,price,"overlap",side),
                                first_strict_penetration_at=first(available,price,price,"strict",side),
                                threshold_unobserved=threshold is None,
                                unobserved_intervals_after_confirmation=sum(s>available for s in seams)))
                for g in detect_fvgs(bars):
                    available=bars[g.created_index]["timestamp"]+tf*MIN
                    lo,hi=g.lower,g.upper
                    side=-1 if hi<current else 1 if lo>current else None
                    if side is None and not include_all:continue
                    far=lo if g.direction==1 else hi
                    overlap=first(available,lo,hi,"overlap",side)
                    fill=first(available,far,far,"threshold",-g.direction)
                    zones.append(dict(timeframe_minutes=tf,anchor=anchor,side=side,gap_direction=g.direction,
                        formation_available_at=available.isoformat(),lower=lo,upper=hi,
                        first_overlap_at=overlap,far_boundary_threshold_at=fill,
                        uncontacted_in_observed_minutes=overlap is None and fill is None,
                        unobserved_intervals_after_formation=sum(s>available for s in seams)))
    return dict(points=points,zones=zones,cut=cut.isoformat(),observed_minutes=len(rows),observed_session_parts=len(parts),
        all_reference_geometry=include_all,current_session_start=parts[-1][0]["timestamp"].isoformat(),
        missing_interval_endpoints=[s.isoformat() for s in seams],
        unobserved_intervals=len(seams),anchors=list(anchors),timeframes=list(TFS),
        pivot_widths=[1,2],within_session_buckets_only=True,across_session_pivots_included=False,
        source_target_selected=None,source_path_clear=None,provider_authenticated=False)

def _path_counter(zones,side):
    """Count exactly the strict directional edge comparisons, including duplicates."""
    edge="lower" if side==1 else "upper"
    pairs=sorted((side*z[edge],z["uncontacted_in_observed_minutes"]) for z in zones)
    edges=[];prefix=[0]
    for price,uncontacted in pairs:
        edges.append(price);prefix.append(prefix[-1]+uncontacted)
    def count(price):
        n=bisect_left(edges,side*price)
        return n,prefix[n]
    return count


def project(inventory,side,history_available_at,chronology):
    """Use decision-close direction, report geometry at earlier trigger cut separately."""
    from datetime import datetime
    def dt(t):return datetime.fromisoformat(t) if t else None
    cut=dt(inventory["cut"]);available_history=dt(history_available_at)
    wick=dt(chronology["first_wick_observed_at"]);close=dt(chronology["first_strict_close_observed_at"])
    if type(side) is not int or side not in (-1,1) or available_history is None or available_history>cut or wick is None or wick>cut or close is not None and not wick<=close<=cut:
        raise ValueError("Invalid objective projection chronology")
    points=[p for p in inventory["points"] if p["side"]==side and p["distance_ticks"]>0]
    zones=[z for z in inventory["zones"] if z["side"]==side]
    count_path=_path_counter(zones,side)
    out=[]
    for p in points:
        path_count,uncontacted_count=count_path(p["price"])
        t=dt(p["first_directional_threshold_at"]);available=dt(p["available_at"])
        states={}
        for k in ("first_wick_observed_at","first_strict_close_observed_at"):
            trigger=dt(chronology[k])
            states[k]=None if trigger is None else dict(
                geometrically_confirmed_by_trigger_close=available<=trigger,
                history_packet_declared_available_by_trigger_close=dt(history_available_at)<=trigger,
                threshold_observed_by_trigger_close=t is not None and t<=trigger)
        out.append(dict(**{k:v for k,v in p.items() if k!="price"},trigger_relations=states,
            path_zone_associations=path_count,uncontacted_path_zone_associations=uncontacted_count))
    return dict(**{k:v for k,v in inventory.items() if k not in ("points","zones")},
        point_references=out,forward_zone_references=zones,point_count=len(out),
        unobserved_point_count=sum(p["threshold_unobserved"] for p in out),
        forward_zone_count=len(zones),uncontacted_forward_zone_count=sum(z["uncontacted_in_observed_minutes"] for z in zones),
        history_packet_declared_available_at=history_available_at,
        origin="decision_completed_close_not_fill",earlier_trigger_directional_distance_not_evaluated=True,
        coverage_absence_not_proof_unreached=True,source_target_rule_confirmed=False)


def trigger_snapshot(inv,side,history_available_at,*,trigger,completed_close):
    """Project all confirmed references at one observed completed-bar cutoff.

    First-event times later than trigger are redacted. This is a retrospective
    reconstruction of available geometry, not a fill or actual timely receipt.
    """
    from datetime import datetime
    def dt(s):return datetime.fromisoformat(s) if s is not None else None
    if inv["all_reference_geometry"] is not True or type(side) is not int or side not in (-1,1):
        raise ValueError("Full reference inventory required")
    cut=dt(inv["cut"]);session=dt(inv["current_session_start"])
    known=dt(history_available_at)
    if trigger is None:return None
    if not session<trigger<=cut or not known<=cut:
        raise ValueError("Invalid trigger cutoff")
    if known>trigger:
        return dict(status="history_not_declared_available_at_trigger",cut=trigger.isoformat(),
            point_references=None,forward_zone_references=None,source_selected=None)
    if type(completed_close) not in (int,float) or not completed_close>0 or completed_close*4!=round(completed_close*4):
        raise ValueError("Invalid completed close")
    def observed(s):return s if s is not None and dt(s)<=trigger else None
    def scope(s):return "prior_session" if dt(s)<session else "current_session"
    def gaps(s):return sum(dt(s)<dt(e)<=trigger for e in inv["missing_interval_endpoints"])
    zones=[]
    for z in inv["zones"]:
        if dt(z["formation_available_at"])>trigger or side*((z["lower"] if side==1 else z["upper"])-completed_close)<=0:continue
        overlap=observed(z["first_overlap_at"]);fill=observed(z["far_boundary_threshold_at"])
        zones.append(dict(timeframe_minutes=z["timeframe_minutes"],anchor=z["anchor"],
            formation_available_at=z["formation_available_at"],gap_direction=z["gap_direction"],
            lower=z["lower"],upper=z["upper"],session_scope=scope(z["formation_available_at"]),
            first_overlap_at=overlap,far_boundary_threshold_at=fill,
            uncontacted_in_observed_minutes=overlap is None and fill is None,
            unobserved_intervals_after_formation=gaps(z["formation_available_at"])))
    count_path=_path_counter(zones,side)
    points=[]
    for p in inv["points"]:
        d=side*(p["price"]-completed_close)
        if p["side"]!=side or d<=0 or dt(p["available_at"])>trigger:continue
        threshold=observed(p["first_directional_threshold_at"])
        path_count,uncontacted_count=count_path(p["price"])
        points.append(dict(timeframe_minutes=p["timeframe_minutes"],anchor=p["anchor"],pivot_width=p["pivot_width"],
            reference_bar_start=p["reference_bar_start"],available_at=p["available_at"],
            distance_ticks=round(d*4),session_scope=scope(p["reference_bar_start"]),
            first_directional_threshold_at=threshold,first_range_overlap_at=observed(p["first_range_overlap_at"]),
            first_strict_penetration_at=observed(p["first_strict_penetration_at"]),threshold_unobserved=threshold is None,
            unobserved_intervals_after_confirmation=gaps(p["available_at"]),
            path_zone_associations=path_count,
            uncontacted_path_zone_associations=uncontacted_count))
    return dict(status="completed_bar_geometry_only",cut=trigger.isoformat(),
        point_references=points,forward_zone_references=zones,
        point_count=len(points),unobserved_point_count=sum(p["threshold_unobserved"] for p in points),
        prior_session_point_count=sum(p["session_scope"]=="prior_session" for p in points),
        current_session_point_count=sum(p["session_scope"]=="current_session" for p in points),
        uncontacted_zone_count=sum(z["uncontacted_in_observed_minutes"] for z in zones),
        origin="trigger_completed_close_not_fill",strictly_forward_zones_only=True,
        coverage_absence_not_proof_unreached=True,source_selected=None,source_path_clear=None)


def trigger_projections(inv,side,history_available_at,chronology,minute_prefix):
    from datetime import datetime
    closes={b.start+MIN:b.close for b in minute_prefix}
    result={}
    for k in ("first_wick_observed_at","first_strict_close_observed_at"):
        t=datetime.fromisoformat(chronology[k]) if chronology[k] is not None else None
        if t is not None and t not in closes:raise ValueError("Trigger close not in bound prefix")
        result[k]=trigger_snapshot(inv,side,history_available_at,trigger=t,completed_close=closes.get(t))
    return result
