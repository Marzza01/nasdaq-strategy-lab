"""M1 example identities and chronology; approximate source drawings, not entry rules."""
from datetime import datetime
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,aggregate,MIN
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs,detect_ifvg_events
from fede_2026_asia_pm_structure_context import pivots
from fede_2026_source_example_path_crosscheck import fit,FRAMES

PUBLIC=ROOT/"reports/fede_2026_m1_poi_target_crosscheck_2026-12-08.json"
# Manual observations on displayed 2104x1184 image, not absolute price scale.
SAMPLES={
 "1176":{"closes":dict(zip([f"09:{i}" for i in range(25,34)],[668,649,695,707,723,516,545,804,688])),
         "marks":{"poi_upper":316,"poi_lower":540,"target_line":959}},
 "1182":{"closes":dict(zip([f"09:{i}" for i in range(25,34)],[642,622,669,680,698,490,518,778,662])),
         "marks":{"poi_upper":290,"poi_lower":513,"target_line":933,"tool_target":956,"tool_entry":661,"tool_stop":508}},
}
OPEN=930
CUT=933
def first(bars,start,end,predicate):
    return next((i for i in range(start,end) if predicate(bars[i])),None)

def review(bars):
    if len(bars)!=960: raise ValueError("Incomplete bounded evening-to-morning prefix")
    origin=bars[0]["timestamp"]
    def clock(i):
        return (origin+i*MIN).astimezone(NY).strftime("%H:%M") if i is not None else None
    def ref(i,side):
        field="high" if side==1 else "low"
        price=bars[i][field]
        known={str(w):[clock(r["available"]) for r in pivots(bars[:CUT],1,w,origin)
                      if r["pivot"]==i and r["side"]==side] for w in (1,2)}
        strict=first(bars,i+1,CUT,lambda x:side*(x[field]-price)>0)
        later=first(bars,CUT,len(bars),lambda x:side*(x[field]-price)>=0)
        recovery=first(bars,strict,CUT,lambda x:side*(x["close"]-price)<0) if strict is not None else None
        return {"origin_bar":clock(i),"pivot_available":known,"first_strict_breach_by_decision":clock(strict),
                "first_touch_by_decision":clock(first(bars,i+1,CUT,lambda x:side*(x[field]-price)>=0)),
                "first_close_inside_after_breach":clock(recovery),"first_later_touch":clock(later)}
    a=aggregate(bars[:CUT//30*30],30)
    gap=next((g for g in detect_fvgs(a,30) if g.created_index==29 and g.direction==-1),None)
    poi=None
    if gap:
        poi={"creation_bar":clock(870),"available":clock(900),
             "first_postformation_contact":clock(first(bars,900,CUT,lambda x:x["high"]>=gap.lower and x["low"]<=gap.upper)),
             "upper_edge_reached_by_decision":any(x["high"]>=gap.upper for x in bars[900:CUT]),
             "first_close_below_lower_after_opening_contact":clock(first(bars,OPEN,CUT,lambda x:x["close"]<gap.lower))}
    frames={}
    lookup={clock(i):b for i,b in enumerate(bars)}
    for frame,v in SAMPLES.items():
        metrics,m,b=fit([lookup[k]["close"] for k in v["closes"]],list(v["closes"].values()))
        marks={k:(y-b)/m for k,y in v["marks"].items()}
        delta={"target_line":round(marks["target_line"]-bars[889]["low"],3)}
        if gap:
            delta.update(poi_upper=round(marks["poi_upper"]-gap.upper,3),poi_lower=round(marks["poi_lower"]-gap.lower,3))
        frames[frame]={"fit":metrics,"mark_minus_local_reference_points":delta,
            "tool_target_minus_line_points":round(marks["tool_target"]-marks["target_line"],3) if "tool_target" in marks else None,
            "tool_entry_minus_inversion_close_points":round(marks["tool_entry"]-bars[932]["close"],3) if "tool_entry" in marks else None}
    events=[e for e in detect_ifvg_events(bars[:CUT],1) if e.signal_direction==-1 and e.inverted_index==932]
    return {"frames":frames,"poi":poi,"target":ref(889,-1),
            "illustrative_highs":[ref(i,1) for i in (910,927)],
            "same_close_inversion_creation_bars":[clock(e.created_index) for e in events]}

def build():
    paths={sym:DATA.with_name(sym+"_1m_sample.csv") for sym in ("NQ","MNQ","ES")}
    start=datetime(2026,8,16,18,tzinfo=NY)
    result={}
    for sym,p in paths.items():
        bars=contiguous(load(p),start,960)
        if bars is None: raise ValueError("Missing source-example prefix")
        result[sym]=review(bars)
    return {"source_id":"IzV6U0RjU7k","case_date":"2026-08-17",
            "frame_hashes":{str(n):sha256((FRAMES/f"full_{n}.jpg").read_bytes()).hexdigest() for n in (1164,1167,1170,1173,1176,1179,1182,1188)},
            "input_hashes":{k:sha256(p.read_bytes()).hexdigest() for k,p in paths.items()},
            "manual_screen_samples":SAMPLES,"symbols":result,
            "illustrative_highs_not_source_selected":True,"exact_feed_verified":False,
            "source_poi_rule_confirmed":False,"source_target_rule_confirmed":False,
            "source_execution_verified":False,"raw_prices_published":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    r=build()
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r["symbols"],indent=2))
