"""Aug20 retrospective short geometry and chronology, not an execution replay."""
from datetime import datetime
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,MIN,load,contiguous,aggregate
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs,detect_ifvg_events
from fede_2026_asia_pm_structure_context import pivots
from fede_2026_source_example_path_crosscheck import fit
from fede_2026_individual_adjudication_queue import PUBLIC as QUEUE

PUBLIC=ROOT/"reports/fede_2026_aug20_short_m3_chronology_2026-12-10.json"
VISUAL=ROOT/"reports/fede_2026_htf_primary_visual_reinspection_2026-12-10.json"
M3=ROOT/"reports/fede_2026_m3_poi_target_crosscheck_2026-12-08.json"
ORIGIN=datetime(2026,8,19,18,tzinfo=NY)
# Approximate manual screen y readings from 980s still, displayed 1649x928.
CLOSE_Y={35:220,36:218,37:238,38:262,39:252,40:391,41:270,42:249,43:202,44:240,45:354}
MARKS={"gap_top":263,"gap_bottom":337,"entry":391,"stop":152,"target_980":694,"target_974":688}

def inspect(bars,sym,queue,m3):
    n=960 # 10:00 NY
    if len(bars)!=n or any(b["timestamp"]!=ORIGIN+i*MIN for i,b in enumerate(bars)):
        raise ValueError("Exact completed prefix required")
    def idx(m):return 900+m
    def clock(i):return (ORIGIN+i*MIN).astimezone(NY).strftime("%H:%M") if i is not None else None
    def first(start,end,fn):return next((i for i in range(start,end) if fn(bars[i])),None)
    def observed(i):return clock(i+1) if i is not None else None
    f,slope,intercept=fit([bars[idx(m)]["close"] for m in CLOSE_Y],list(CLOSE_Y.values()))
    def mark(y):return (y-intercept)/slope
    cut=idx(41);prefix=bars[:cut]
    es=[e for e in detect_ifvg_events(prefix,1) if e.signal_direction==-1 and e.inverted_index==cut-1]
    gaps=[]
    for e in es:
        i=e.created_index
        wick=first(i+1,cut,lambda b:b["low"]<e.lower)
        matches=[r["id"] for r in queue if r["instrument"]==sym and r["formation"]== (ORIGIN+i*MIN).astimezone(NY).isoformat() and r["observed_at"]==(ORIGIN+cut*MIN).astimezone(NY).isoformat() and r["direction"]=="bearish"]
        gaps.append({"formed_bar":clock(i),"available":clock(i+1),"wick_observed":observed(wick),
            "strict_close_observed":clock(cut),"upper_mark_minus_edge_points":round(mark(MARKS["gap_top"])-e.upper,3),
            "lower_mark_minus_edge_points":round(mark(MARKS["gap_bottom"])-e.lower,3),"queue_record_ids":matches,"source_selected":None})
    refs=[]
    for minute in (31,35,36,37):
        i=idx(minute);px=bars[i]["high"]
        breach=first(i+1,cut,lambda b:b["high"]>px)
        reclaim=first(breach,cut,lambda b:b["close"]<px) if breach is not None else None
        refs.append({"bar":clock(i),"breach_observed":observed(breach),"reclaim_observed":observed(reclaim),
            "pivot_confirmed_by_breach_start":{str(w):any(r["pivot"]==i and r["side"]==1 and r["available"]<=breach for r in pivots(prefix,1,w,ORIGIN)) if breach is not None else None for w in (1,2)},"source_selected":None})
    pois={}
    for tf in (5,15,30):
        a=aggregate(prefix[:cut//tf*tf],tf); rows=[]
        for g in detect_fvgs(a,tf):
            if g.direction!=-1:continue
            ready=(g.created_index+1)*tf
            if ready>cut:raise ValueError("Future zone")
            contact=first(max(ready,930),cut,lambda b:b["high"]>=g.lower and b["low"]<=g.upper)
            if contact is None:continue
            rows.append({"available":clock(ready),"session_first_overlap_observed":observed(contact),
                "far_threshold_observed":observed(first(max(ready,930),cut,lambda b:b["high"]>=g.upper)),
                "cut_close_below":prefix[-1]["close"]<g.lower})
        pois[str(tf)]=rows
    result={"fit":f,"gap_candidates":gaps,"reference_comparators":refs,"poi_overlap_inventory":pois,
            "drawing_entry_minus_cut_close_points":round(mark(MARKS["entry"])-prefix[-1]["close"],3),
            "drawing_stop_distance_points":round(mark(MARKS["stop"])-mark(MARKS["entry"]),3),
            "drawing_target_980_distance_points":round(mark(MARKS["entry"])-mark(MARKS["target_980"]),3),
            "retrospective_thresholds":None}
    if sym in ("NQ","MNQ"):
        entry=prefix[-1]["close"]; ref=bars[920]["low"] # 09:20
        breach=first(921,n,lambda b:b["low"]<ref)
        recovery=first(breach,n,lambda b:b["close"]>ref) if breach is not None else None
        if clock(breach)!=m3["swept_low"]["first_strict_breach_bar"] or clock(recovery)!=m3["swept_low"]["first_recovery_close_bar"]:raise ValueError("M3 chronology mismatch")
        result["retrospective_thresholds"]={"anchor":"09:40 local close, not actual entry",
            "first_low_at_or_below_close_minus_79_25":observed(first(cut,n,lambda b:b["low"]<=entry-79.25)),
            "first_low_at_or_below_close_minus_81":observed(first(cut,n,lambda b:b["low"]<=entry-81)),
            "first_high_at_or_above_close_plus_63_75":observed(first(cut,n,lambda b:b["high"]>=entry+63.75)),
            "m3_reference_first_breach_observed":observed(breach),"m3_reference_first_recovery_observed":observed(recovery),
            "m3_context_cut":"09:55","native_m3_trigger_available":False,"intrabar_order_resolved":False}
    return result

def build():
    q=json.loads(QUEUE.read_text(encoding="utf-8-sig"));v=json.loads(VISUAL.read_text(encoding="utf-8-sig"));m=json.loads(M3.read_text(encoding="utf-8-sig"))
    if any(x["source_id"]!="IzV6U0RjU7k" for x in (q,v,m)) or q["source_assertions_added"] or v["source_assertions_added"] or m["source_execution_verified"]:raise ValueError("Expected unresolved evidence")
    out={}; hashes={}
    for sym in ("NQ","MNQ","ES"):
        p=DATA.with_name(sym+"_1m_sample.csv");h=sha256(p.read_bytes()).hexdigest();hashes[sym]=h
        if h!=m["input_hashes"][sym] or sym in q["input_hashes"] and h!=q["input_hashes"][sym]:raise ValueError("Input mismatch")
        bars=contiguous(load(p),ORIGIN,960)
        if bars is None:raise ValueError("Missing minute coverage")
        out[sym]=inspect(bars,sym,q["records"],m["symbols"][sym])
    return {"source_id":"IzV6U0RjU7k","input_hashes":hashes,"report_hashes":{p.name:sha256(p.read_bytes()).hexdigest() for p in (QUEUE,VISUAL,M3)},
        "frame_980_sha256":next(r["sha256"] for r in v["frames"] if r["video_offset_seconds"]==980),
        "manual_display_close_y":{str(k):v for k,v in CLOSE_Y.items()},"manual_display_marks":MARKS,"symbols":out,
        "source_model":None,"source_selected_gap":None,"source_selected_poi":None,"source_actual_execution":None,
        "source_prior_opportunity_certified":False,"source_assertions_added":0,"execution_authorized":False,"signals":0,"backtest_trades":0,
        "scope":"Retrospective screen fit and bounded local geometry; threshold contacts after cut not fills; ES control only; no source feed identity."}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
