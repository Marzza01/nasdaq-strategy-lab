"""Observed minute thresholds, not source-certified mitigation or transactions."""
from datetime import datetime,timedelta
from fractions import Fraction
from fede_day17_19_execution_review import ticks
MIN=timedelta(minutes=1)

def observe(reference,parts,cut,coverage):
    av=datetime.fromisoformat(reference["available_at"])
    lo,hi=reference["lower_ticks"],reference["upper_ticks"]
    if av>cut or lo>hi:raise ValueError("Invalid period reach reference")
    xs=[(b["timestamp"]+MIN,ticks(b["low"]),ticks(b["high"]),ticks(b["close"]))
        for p in parts for b in p if av<=b["timestamp"] and b["timestamp"]+MIN<=cut]
    def first(pred):
        return next((t.isoformat() for t,l,h,c in xs if pred(l,h,c)),None)
    result=dict(observed_minutes=len(xs),observation_start=av.isoformat(),cut=cut.isoformat(),
        first_range_overlap_at=first(lambda l,h,c:l<=hi and h>=lo),
        first_upper_threshold_at=first(lambda l,h,c:h>=hi),
        first_lower_threshold_at=first(lambda l,h,c:l<=lo),
        first_strict_above_at=first(lambda l,h,c:h>hi),
        first_strict_below_at=first(lambda l,h,c:l<lo),
        first_close_above_at=first(lambda l,h,c:c>hi),
        first_close_below_at=first(lambda l,h,c:c<lo),
        excluded_nominal_dates_after_formation=[d for d in coverage["excluded_calendar_dates"] if d>reference["period_dates"][-1]],
        policy_roll_between_reference_and_decision=reference["policy_roll_between_reference_and_decision"],
        scheduled_breaks_not_observed=True,exact_exchange_coverage_authenticated=False,
        absence_not_proof_unreached=True,source_mitigation_confirmed=False)
    if reference["kind"]=="daily_fvg":
        d=-reference["geometry_direction"]
        near,far=(lo,hi) if d==1 else (hi,lo)
        def extremum(l,h):return h if d==1 else l
        depth=max((max(0,min(hi-lo,d*(extremum(l,h)-near))) for _,l,h,_ in xs),default=0)
        result["gap_fill_comparators"]=dict(direction=d,near_ticks=near,far_ticks=far,
            first_near_threshold_at=first(lambda l,h,c:d*(extremum(l,h)-near)>=0),
            first_far_threshold_at=first(lambda l,h,c:d*(extremum(l,h)-far)>=0),
            first_close_beyond_far_at=first(lambda l,h,c:d*(c-far)>0),
            maximum_threshold_depth_fraction=str(Fraction(depth,hi-lo)),
            threshold_crossing_not_continuous_fill=True)
    return result
