"""Compare the archived October 9 visual with 30s market data, not native 15s.
No source execution inference; all published prices are relative tick offsets.
"""
import json
from hashlib import sha256
from pathlib import Path
import pandas as pd
from fede_october_native_data414 import MONTHS,window,coverage,file_hash,PUBLIC as COVERAGE_REPORT
from fede_2026_subminute_coverage import aggregate_complete
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs
from fede_2026_bound_context_review import digest
from fede_2026_asia_pm_candidates import ROOT
from fede_2026_october_profile import REPORT,REPORT_SHA
from fede_local_journal_backup import write_new

PUBLIC=ROOT/"reports/fede_october_30s_visual_section415_2026-12-12.json"
FRAME="3f2397cbe3cd50c79544a2a4620545e749608fee610eab3a039bd2f6d4e1faa4"
FRAME30="cfe8e911ffedbd6670ff0749759579bd9200e7d9cf829579cb5fd39ca87c7ed0"
# Read labels in existing frame25: entry, target, stop. Values in quarter-point ticks.
BASE=124090
LABELS=((508,0),(174,173),(746,-123))
ZONE_Y=(476,604)
CLOSE_Y={"10:11:00":686,"10:11:30":571,"10:12:00":508,"10:12:30":398,
         "10:13:00":419,"10:13:30":552,"10:14:00":495,"10:14:30":475,"10:15:00":513}
SOURCE_15S_ZONE=(-51,17)  # labelled Fibonacci endpoints in archived frame13
CUT="10:15:30"

def calibration(labels=LABELS):
    # Least squares, pixel position as a function of relative ticks.
    n=len(labels);mx=sum(x for _,x in labels)/n;my=sum(y for y,_ in labels)/n
    slope=sum((x-mx)*(y-my) for y,x in labels)/sum((x-mx)**2 for _,x in labels)
    return my-slope*mx,slope

def inspect(rows):
    if len(rows)!=150:raise ValueError("Exact 75-minute 30s window required")
    a,_=window("2026-10-09")
    if any(r["timestamp"]!=a+pd.Timedelta(seconds=30*i) for i,r in enumerate(rows)):raise ValueError("Continuous 30s prefix required")
    fmt=lambda t:t.tz_convert(NY).strftime("%H:%M:%S")
    bars=[r for r in rows if fmt(r["timestamp"]+pd.Timedelta(seconds=30))<=CUT]
    offset,slope=calibration()
    def y(x):return offset+slope*x
    def at(j):return fmt(bars[j]["timestamp"]+pd.Timedelta(seconds=30)) if j is not None else None
    close_fit=[]
    for r in bars:
        t=fmt(r["timestamp"])
        if t in CLOSE_Y:
            close_fit.append(dict(bar=t,absolute_pixel_error=round(abs(y(r["close"]-BASE)-CLOSE_Y[t]),3)))
    if len(close_fit)!=len(CLOSE_Y):raise ValueError("Missing visible candles")
    gaps=[]
    for g in detect_fvgs(bars):
        i=g.created_index
        if g.direction!=-1:continue
        lo,hi=int(g.lower)-BASE,int(g.upper)-BASE
        # Compare the two visible edges independently, rather than select by a single edge.
        errors=[abs(y(hi)-ZONE_Y[0]),abs(y(lo)-ZONE_Y[1])]
        w=next((j for j in range(i+1,len(bars)) if bars[j]["high"]>g.upper),None)
        m=next((j for j in range(i+1,len(bars)) if 2*bars[j]["close"]>g.lower+g.upper),None)
        c=next((j for j in range(i+1,len(bars)) if bars[j]["close"]>g.upper),None)
        gaps.append(dict(formation_bar=fmt(bars[i]["timestamp"]),available_at=at(i),triplet_start=fmt(bars[i-2]["timestamp"]),
           width_ticks=hi-lo,edge_offsets_ticks=[lo,hi],edge_error_px=[round(e,3) for e in errors],
           max_edge_error_px=round(max(errors),3),first_wick_available=at(w),first_midpoint_close_available=at(m),
           first_far_close_available=at(c),source_selected=None))
    gaps.sort(key=lambda x:x["max_edge_error_px"])
    lower_line=(ZONE_Y[1]-offset)/slope;upper_line=(ZONE_Y[0]-offset)/slope
    example=next(x for x in gaps if x["formation_bar"]=="10:11:30")
    # Predeclared engineering tolerance of 3/6/12 pixels, not a source rule.
    return dict(cut_ny=CUT,visual_calibration=dict(slope_px_per_tick=round(slope,6),
         label_max_error_px=round(max(abs(y(x)-v) for v,x in LABELS),3),
         close_samples=close_fit,max_close_error_px=max(x["absolute_pixel_error"] for x in close_fit),
         estimated_zone_offsets_ticks=[round(lower_line,3),round(upper_line,3)],
         source_15s_fibonacci_offsets_ticks=list(SOURCE_15S_ZONE),
         projected_15s_zone_edge_errors_px=[round(abs(y(SOURCE_15S_ZONE[1])-ZONE_Y[0]),3),round(abs(y(SOURCE_15S_ZONE[0])-ZONE_Y[1]),3)]),
         bearish_gap_count=len(gaps),closest_gaps=gaps[:5],
         matching_both_edges={str(t):sum(x["max_edge_error_px"]<=t for x in gaps) for t in (3,6,12)},
         local_30s_candidate=example,source_30s_confirmation_selected=None,
         paper_position=dict(contracts_visible=6,displayed_target_distance_ticks=173,displayed_stop_distance_ticks=123,
            actual_execution_authenticated=False),raw_prices_published=False)

def build():
    parent=json.loads(REPORT.read_text(encoding="utf-8"))
    if digest(parent)!=REPORT_SHA:raise ValueError("Source report identity mismatch")
    d=ROOT/"reports/_source_video_temp/section409"
    for n,h in ((13,FRAME),(25,FRAME30)):
        if sha256((d/f"f95Gt3-iIvo_{n}.jpg").read_bytes()).hexdigest()!=h:raise ValueError("Frame identity mismatch")
    p=MONTHS/"cme.mnq.bars.10s.2026-10.parquet"
    cov=json.loads(COVERAGE_REPORT.read_text(encoding="utf-8"))
    if file_hash(p)!=cov["source_files"][p.name]:raise ValueError("Archive identity mismatch")
    a,b=window("2026-10-09");data=pd.read_parquet(p);data=data[(data.ts>=a)&(data.ts<b)]
    f,_=aggregate_complete(data,30)
    if not coverage(f,a,b,30)["complete"]:raise ValueError("Missing 30s bars")
    rows=[dict(timestamp=t,**{k:int(round(v[k]*4)) for k in ("open","high","low","close")}) for t,v in f.iterrows()]
    if any(abs(float(v[k])*4-r[k])>1e-8 for (_,v),r in zip(f.iterrows(),rows) for k in ("open","high","low","close")):raise ValueError("Off tick grid")
    return dict(section=415,source_video_id="f95Gt3-iIvo",source_report_sha256=REPORT_SHA,
       coverage_report_sha256=digest(cov),market_file_sha256=file_hash(p),
       chart_date="2026-10-09",frame_15s_sha256=FRAME,frame_30s_sha256=FRAME30,
       video_relative_offsets=[13,25],visual_readings_approximate=True,
       visual_close_samples_are_not_independent_holdout=True,source_candle_completion_authenticated=False,
       later_management_clip_retrieved=False,later_clip_failure="HTTP 403; existing archived frames only",
       comparison=inspect(rows),native_15s_available=False,source_exact_stop_amendments=None,
       source_exact_additions=None,source_model_certified=False,provider_authenticated=False,
       execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False,official_results_changed=False)

if __name__=="__main__":
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"));print(json.dumps(r,indent=2))
