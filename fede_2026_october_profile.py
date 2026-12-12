"""Independent October documentary profile and closed-bar research comparator.
No automatic candidate selection, signals, execution or change to August V2.
"""
from datetime import datetime,timedelta,timezone,time
from pathlib import Path
import argparse,json
from fede_2026_asia_pm_candidates import ROOT
from fede_2026_bound_context_review import digest
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs
from fede_local_journal_backup import write_new
from fede_local_journal_ui import strict_json

REPORT=ROOT/"reports/fede_2026_october_source_review_section409_2026-12-12.json"
REPORT_SHA="5208c71a471510faef24ff96b9875442f09d859855359ceb0f9e976fc8a140a0"
PROFILE="fede_october_2026_documentary/v1"
FIELDS=("open_ticks","high_ticks","low_ticks","close_ticks")
MAX_ROWS=4000

def profile():
    r=json.loads(REPORT.read_text(encoding="utf-8"))
    if digest(r)!=REPORT_SHA or not r["august_model_unchanged"] or r["october_profile_certified"]:
        raise ValueError("October source identity mismatch")
    return dict(profile=PROFILE,source_report_sha256=REPORT_SHA,publication_dates=["2026-10-16","2026-10-28"],
        ny_clock=dict(start="09:30",end="10:15",spoken_minutes=40,literal_minutes=45,boundary_policy="half_open_comparator_only"),
        daily_context=r["october_16"]["daily_context_tf"],prior_daily_close_considered=True,liquidity_considered=True,
        opposite_candle_close_documented=True,midpoint_example="bullish_15s_anticipatory",
        bearish_midpoint_symmetry_confirmed=False,first_eligible_selector=None,exact_invalidation_rule=None,
        additional_confirmation_seconds_example=30,source_profile_certified=False,august_v2_unchanged=True)

def clock(s):
    if not isinstance(s,str):raise ValueError("ISO timestamp required")
    t=datetime.fromisoformat(s)
    if t.utcoffset() is None:raise ValueError("Offset-aware timestamp required")
    return t.astimezone(timezone.utc)

def normalize(packet):
    if set(packet)!={"instrument","feed_id","provenance","cadence_seconds","start","cut","bars","formation_bar"}:
        raise ValueError("Exact October comparison request required")
    for k in ("instrument","feed_id"):
        if not isinstance(packet[k],str) or not packet[k].strip():raise ValueError("Explicit instrument and feed required")
    if packet["provenance"] not in ("declared_native_closed_bars","synthetic_test"):
        raise ValueError("Explicit provenance required; no subdivision of coarser bars")
    sec=packet["cadence_seconds"]
    if type(sec) is not int or sec not in (15,30,60):raise ValueError("Unsupported cadence")
    step=timedelta(seconds=sec)
    start,cut,formation=(clock(packet[k]) for k in ("start","cut","formation_bar"))
    if any(t.microsecond or int(t.timestamp())%sec for t in (start,cut,formation)):
        raise ValueError("Cadence alignment required")
    if not isinstance(packet["bars"],list) or not 3<=len(packet["bars"])<=MAX_ROWS or cut!=start+len(packet["bars"])*step:
        raise ValueError("Exact bounded completed prefix required")
    rows=[]
    for i,b in enumerate(packet["bars"]):
        if not isinstance(b,dict) or set(b)!={"timestamp",*FIELDS} or clock(b["timestamp"])!=start+i*step:
            raise ValueError("Continuous closed bars required")
        if any(type(b[k]) is not int or not 0<b[k]<10**9 for k in FIELDS):raise ValueError("Positive integer ticks required")
        o,h,l,c=(b[k] for k in FIELDS)
        if not l<=min(o,c)<=max(o,c)<=h:raise ValueError("Invalid OHLC")
        rows.append(dict(timestamp=(start+i*step).isoformat(),open=o,high=h,low=l,close=c))
    i=(formation-start)//step
    if not 2<=i<len(rows):raise ValueError("Formation outside completed prefix")
    return rows,start,cut,step,i

def review(packet):
    cfg=profile()
    rows,start,cut,step,i=normalize(packet)
    g=next((g for g in detect_fvgs(rows) if g.created_index==i),None)
    if g is None:raise ValueError("Selected triplet is not an FVG")
    lower,upper=int(g.lower),int(g.upper);side=-g.direction
    first=dict(wick_far=None,midpoint_close=None,far_close=None,midpoint_directional_body=None,far_directional_body=None,midpoint_equal=None,far_equal=None)
    mid=lower+upper;edge=upper if side==1 else lower
    for j,b in enumerate(rows[i+1:],i+1):
        c,o=b["close"],b["open"];w=b["high"] if side==1 else b["low"]
        m=side*(2*c-mid);f=side*(c-edge);body=side*(c-o)>0
        checks=dict(wick_far=side*(w-edge)>0,midpoint_close=m>0,far_close=f>0,
            midpoint_directional_body=m>0 and body,far_directional_body=f>0 and body,midpoint_equal=m==0,far_equal=f==0)
        for k,v in checks.items():
            if v and first[k] is None:first[k]=(start+(j+1)*step).isoformat()
    def clock_state(t):
        if t is None:return None
        local=clock(t).astimezone(NY)
        return dict(ny_time=local.isoformat(),inside_october_window=time(9,30)<=local.time()<time(10,15))
    result=dict(format="fede_october_ifvg_comparison/v1",profile=cfg,instrument=packet["instrument"],feed_id=packet["feed_id"],
        provenance=packet["provenance"],cadence_seconds=packet["cadence_seconds"],cut=cut.isoformat(),
        prefix_sha256=digest(rows),formation_bar=rows[i]["timestamp"],available_at=(start+(i+1)*step).isoformat(),
        gap=dict(lower_ticks=lower,upper_ticks=upper,original_direction=g.direction,comparison_direction=side),
        first_observations=first,window_observations={k:clock_state(v) for k,v in first.items()},
        midpoint_scope="bullish_15s_example_comparison" if side==1 and step.total_seconds()==15 else "engineering_extrapolation_only",
        directional_body_is_engineering_comparator=True,strict_inequality_is_engineering_comparator=True,
        same_bar_order_resolved=False,source_gap_selected=None,source_acceptance_time=None,source_profile_certified=False,
        provider_authenticated=False,native_provenance_verified=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(result,review_sha256=digest(result))

def verify(packet,result):
    if review(packet)!=result:raise ValueError("Review reproduction mismatch")
    return True

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--request",required=True);p.add_argument("--output",required=True)
    a=p.parse_args()
    with Path(a.request).open("rb") as f:raw=f.read(4*1024*1024+1)
    if len(raw)>4*1024*1024:raise ValueError("Request too large")
    r=review(strict_json(raw.decode("utf-8-sig")))
    write_new(a.output,json.dumps(r,sort_keys=True,indent=2,allow_nan=False).encode("utf-8"))
    print(r["review_sha256"])
if __name__=="__main__":main()
