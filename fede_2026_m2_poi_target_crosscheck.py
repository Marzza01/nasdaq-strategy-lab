"""M2 source-example POI and liquidity identity crosscheck, not a trading rule."""
from datetime import datetime
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,aggregate,MIN
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs,detect_ifvg_events
from fede_2026_asia_pm_structure_context import pivots
from fede_2026_source_example_path_crosscheck import fit,FRAMES

PUBLIC=ROOT/"reports/fede_2026_m2_poi_target_crosscheck_2026-12-08.json"
# Manually read screen coordinates, 2104x1184 display; no absolute price axis.
SAMPLES={
 1050:{"tf":5,"closes":{"09:00":369,"09:05":287,"09:10":250,"09:15":248,"09:20":174,"09:25":327,"09:30":405,"09:35":683,"09:40":617},
       "marks":{"poi_upper":487,"poi_lower":549,"target_line":963}},
 1053:{"tf":1,"closes":dict(zip([f"09:{i}" for i in range(36,45)],[544,535,594,666,647,725,639,576,599])),
       "marks":{"poi_upper":472,"poi_lower":546,"target_line":946}},
 1081:{"tf":1,"closes":dict(zip([f"09:{i}" for i in range(36,45)],[380,367,457,569,539,658,528,430,467])),
       "marks":{"poi_upper":269,"poi_lower":385,"intermediate_line":720,"target_line":999,"tool_target":1015,"tool_entry":528,"tool_stop":337}},
}
def clock(t):
    return t.astimezone(NY).strftime("%H:%M")

def first_observed(bars,start,end,price,field):
    return next((i for i in range(start,end) if (bars[i][field]<=price if field=="low" else bars[i][field]>=price)),None)

def review(bars):
    if len(bars)!=170:
        raise ValueError("Bounded 07:00-09:50 sample required")
    a=aggregate(bars,5); origin=bars[0]["timestamp"]
    target=a[9]["low"]; intermediate=bars[162]["low"]
    cut=167 # completed 09:46 candle, available 09:47
    gap=next((g for g in detect_fvgs(a,5) if g.created_index==32 and g.direction==-1),None)
    fitted={}
    for frame,sample in SAMPLES.items():
        series=bars if sample["tf"]==1 else a
        lookup={clock(b["timestamp"]):b["close"] for b in series}
        metrics,m,b=fit([lookup[k] for k in sample["closes"]],list(sample["closes"].values()))
        marks={k:(y-b)/m for k,y in sample["marks"].items()}
        delta={k:round(marks[k]-price,3) for k,price in (
           ("target_line",target),("intermediate_line",intermediate),
           ("tool_entry",bars[166]["close"]),("tool_stop",bars[165]["high"])) if k in marks}
        if gap:
            delta.update(poi_upper=round(marks["poi_upper"]-gap.upper,3),
                         poi_lower=round(marks["poi_lower"]-gap.lower,3))
        fitted[str(frame)]={"fit":metrics,"mark_minus_local_reference_points":delta,
            "tool_target_minus_line_points":round(marks["tool_target"]-marks["target_line"],3) if "tool_target" in marks else None}
    def refs(tf,pivot):
        return {str(w):[clock(origin+r["available"]*MIN) for r in pivots(bars,tf,w,origin) if r["side"]==-1 and r["pivot"]==pivot] for w in (1,2)}
    def hit(price,start,end):
        i=first_observed(bars,start,end,price,"low")
        return None if i is None else clock(bars[i]["timestamp"])
    poi=None
    if gap:
        contacts=[i for i in range(165,cut) if bars[i]["high"]>=gap.lower and bars[i]["low"]<=gap.upper]
        poi={"creation_bar":"09:40","available":"09:45","first_postformation_contact_bar":clock(bars[contacts[0]]["timestamp"]) if contacts else None,
             "contact_by_inversion":bool(contacts),"upper_edge_reached_by_inversion":any(bars[i]["high"]>=gap.upper for i in range(165,cut)),
             "decision_close_below_lower":bars[166]["close"]<gap.lower}
    events=[e for e in detect_ifvg_events(bars,1) if e.created_index==164 and e.inverted_index==166 and e.signal_direction==-1]
    return {"frames":fitted,"five_minute_poi":poi,"one_minute_inversion_identity":len(events)==1,
        "target":{"origin_bar":"07:45","pivot_available":refs(5,45),
            "first_hit_after_bar_before_decision":hit(target,50,cut),"first_hit_after_decision":hit(target,cut,len(bars))},
        "intermediate":{"origin_bar":"09:42","pivot_available":refs(1,162),
            "first_hit_after_bar_before_decision":hit(intermediate,163,cut),"first_hit_after_decision":hit(intermediate,cut,len(bars))}}

def build():
    paths={sym:DATA.with_name(sym+"_1m_sample.csv") for sym in ("NQ","MNQ","ES")}
    start=datetime(2026,8,19,7,0,tzinfo=NY)
    results={}
    for sym,p in paths.items():
        bars=contiguous(load(p),start,170)
        if bars is None: raise ValueError("Missing source-example minutes")
        results[sym]=review(bars)
    return {"source_id":"IzV6U0RjU7k","case_date":"2026-08-19",
        "frame_hashes":{str(n):sha256((FRAMES/f"full_{n}.jpg").read_bytes()).hexdigest() for n in (1038,1044,1050,1053,1056,1081)},
        "input_hashes":{k:sha256(p.read_bytes()).hexdigest() for k,p in paths.items()},
        "manual_screen_samples":{str(k):v for k,v in SAMPLES.items()},"symbols":results,
        "source_drawings_approximate":True,"exact_poi_bounds_verified":False,
        "target_selection_rule_confirmed":False,"source_execution_verified":False,
        "raw_prices_published":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    r=build()
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r["symbols"],indent=2))
