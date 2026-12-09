"""M3 source context crosscheck; no synthetic subminute OHLC or trigger promotion."""
from datetime import datetime
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,aggregate,MIN
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs
from fede_2026_asia_pm_structure_context import pivots
from fede_2026_source_example_path_crosscheck import fit,FRAMES

PUBLIC=ROOT/"reports/fede_2026_m3_poi_target_crosscheck_2026-12-08.json"
# On 30s frames only sample the second half-minute close of each completed minute.
# All coordinates manually read on the displayed 2104x1184 image.
SAMPLES={
 "880":{"tf":5,"closes":dict(zip(range(5,85,5),[662,775,776,665,759,789,793,699,604,464,461,383,463,492,492,454])),
        "marks":{"poi_upper":589,"poi_lower":687,"swept_line":554}},
 "895":{"tf":1,"closes":dict(zip(range(105,116),[291,360,405,477,412,436,514,676,646,478,345])),
        "marks":{"poi_upper":705,"poi_lower":798,"swept_line":666}},
 "915":{"tf":1,"closes":dict(zip(range(105,116),[306,403,462,576,479,513,630,867,824,577,381])),
        "marks":{"poi_upper":910,"poi_lower":1048,"swept_line":853,"upper_line":364,"tool_target":562}},
}
# JSON-compatible source annotation keys.
SAMPLES={k:{**v,"closes":{str(i):y for i,y in v["closes"].items()}} for k,v in SAMPLES.items()}
def clock(origin,i):
    return (origin+i*MIN).astimezone(NY).strftime("%H:%M") if i is not None else None

def review(bars):
    if len(bars)!=125: raise ValueError("Bounded 08:00-10:05 prefix required")
    origin=bars[0]["timestamp"]
    a=aggregate(bars,5)
    # Reference 09:20 minute is also low of 09:20 5m candle in NQ/MNQ.
    low=bars[80]["low"]; high=bars[108]["high"]
    cut=115 # end of 09:54 minute; not an adjudicated 30s signal time
    g=next((g for g in detect_fvgs(a[:cut//5],5) if g.created_index==10 and g.direction==1),None)
    frames={}
    for frame,v in SAMPLES.items():
        f,m,c=fit([(bars if v["tf"]==1 else a)[int(i)//v["tf"]]["close"] for i in v["closes"]],list(v["closes"].values()))
        marks={k:(y-c)/m for k,y in v["marks"].items()}
        delta={"swept_line":round(marks["swept_line"]-low,3)}
        if g:
            delta.update(poi_upper=round(marks["poi_upper"]-g.upper,3),poi_lower=round(marks["poi_lower"]-g.lower,3))
        if "upper_line" in marks:
            delta["upper_line"]=round(marks["upper_line"]-high,3)
        frames[frame]={"fit":f,"mark_minus_local_reference_points":delta,
          "tool_target_minus_upper_line_points":round(marks["tool_target"]-marks["upper_line"],3) if "tool_target" in marks else None}
    def first(start,end,fn):
        return next((i for i in range(start,end) if fn(bars[i])),None)
    def known(tf,i,side):
        return {str(w):[clock(origin,r["available"]) for r in pivots(bars[:cut],tf,w,origin) if r["pivot"]==i and r["side"]==side] for w in (1,2)}
    breach=first(81,cut,lambda b:b["low"]<low)
    recovery=first(breach,cut,lambda b:b["close"]>low) if breach is not None else None
    poi=None
    if g:
        contact=first(55,cut,lambda b:b["low"]<=g.upper and b["high"]>=g.lower)
        poi={"formation_bar":"08:50","available":"08:55","first_contact_bar":clock(origin,contact),
             "lower_edge_reached_by_cut":any(b["low"]<=g.lower for b in bars[55:cut])}
    return {"frames":frames,"poi":poi,
      "swept_low":{"bar":"09:20","1m_confirmed":known(1,80,-1),"5m_confirmed":known(5,80,-1),
        "first_strict_breach_bar":clock(origin,breach),"first_recovery_close_bar":clock(origin,recovery),
        "1m_close_below_observed":any(b["close"]<low for b in bars[81:cut]),
        "5m_close_below_observed":any(b["close"]<low for b in a[17:cut//5])},
      "upper_reference":{"bar":"09:48","1m_confirmed":known(1,108,1),
        "first_touch_after_origin_by_cut":clock(origin,first(109,cut,lambda b:b["high"]>=high)),
        "first_touch_after_cut":clock(origin,first(cut,len(bars),lambda b:b["high"]>=high))}}

def build():
    paths={sym:DATA.with_name(sym+"_1m_sample.csv") for sym in ("NQ","MNQ","ES")}
    start=datetime(2026,8,20,8,tzinfo=NY)
    result={}
    for sym,p in paths.items():
        bars=contiguous(load(p),start,125)
        if bars is None: raise ValueError("Missing source-example minutes")
        result[sym]=review(bars)
    return {"source_id":"IzV6U0RjU7k","case_date":"2026-08-20",
      "frame_hashes":{str(n):sha256((FRAMES/f"full_{n}.jpg").read_bytes()).hexdigest() for n in (835,850,865,880,888,895,915,928)},
      "input_hashes":{k:sha256(p.read_bytes()).hexdigest() for k,p in paths.items()},
      "manual_screen_samples":SAMPLES,"symbols":result,
      "context_cut":"09:55","subminute_ohlc_verified":False,"source_30s_trigger_adjudicated":False,
      "exact_poi_bounds_verified":False,"target_selection_rule_confirmed":False,"source_execution_verified":False,
      "raw_prices_published":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    r=build()
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r["symbols"],indent=2))
