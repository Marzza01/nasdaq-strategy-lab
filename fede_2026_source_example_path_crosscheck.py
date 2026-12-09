"""Compare sampled source chart geometry with local NQ/MNQ/ES bars.

Pixel annotations are approximate manual reads on 2104x1184 displayed frames.
No exact symbol/feed, source rule, or trade eligibility certification.
"""
from datetime import datetime,timedelta
from collections import Counter
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT, DATA, load, MIN
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs, detect_ifvg_events

PUBLIC=ROOT/"reports/fede_2026_source_example_path_crosscheck_2026-12-08.json"
FRAMES=ROOT/"data/derived/fede_full_session/source_path_review"
CASES={
 "M1":{"day":"2026-08-17","start":"09:24","end":"09:36","frame":1176,
       "close_y":{"09:25":669,"09:26":649,"09:27":695,"09:28":708,"09:29":723,
                  "09:30":516,"09:31":545,"09:32":804,"09:33":688},
       "inversion_bar":"09:32","local_leg":"09:29","source_marked_gap":False},
 "M2":{"day":"2026-08-19","start":"09:36","end":"09:50","frame":1062,
       "close_y":{"09:37":388,"09:38":526,"09:39":698,"09:40":653,"09:41":835,
                  "09:42":635,"09:43":483,"09:44":539,"09:45":564},
       "inversion_bar":"09:46","local_leg":"09:42","source_marked_gap":True},
}

def fit(prices,pixels):
    if len(prices)!=len(pixels) or len(prices)<3:
        raise ValueError("Insufficient paired observations")
    mx=sum(prices)/len(prices);my=sum(pixels)/len(pixels)
    xx=sum((x-mx)**2 for x in prices)
    if xx==0:
        raise ValueError("Constant prices")
    slope=sum((x-mx)*(y-my) for x,y in zip(prices,pixels))/xx
    intercept=my-slope*mx
    errors=[abs(y-(slope*x+intercept)) for x,y in zip(prices,pixels)]
    span=max(pixels)-min(pixels)
    if span<=0:
        raise ValueError("Constant pixels")
    return {"negative_slope":slope<0,"normalized_rmse":round((sum(e*e for e in errors)/len(errors))**0.5/span,6),
            "max_error_pixels":round(max(errors),2)},slope,intercept

def clock(b):
    return b["timestamp"].astimezone(NY).strftime("%H:%M")

def review(bars,case):
    times={clock(b):b for b in bars}
    keys=list(case["close_y"])
    metrics,slope,intercept=fit([times[k]["close"] for k in keys],list(case["close_y"].values()))
    events=detect_ifvg_events(bars,1)
    selected=[e for e in events if e.signal_direction==-1 and clock(bars[e.inverted_index])==case["inversion_bar"]]
    gaps=[]
    for e in selected:
        first_wick=next((i for i in range(e.created_index+1,e.inverted_index+1) if bars[i]["low"]<e.lower),None)
        if first_wick is None:
            raise ValueError("Strict close without wick")
        origin_start=e.created_index-2
        gaps.append({"creation_bar":clock(bars[e.created_index]),"first_strict_wick_bar":clock(bars[first_wick]),
            "strict_close_bar":clock(bars[e.inverted_index]),
            "wick_precedes_close":first_wick<e.inverted_index,
            "triplet_inside_local_leg":clock(bars[origin_start])>=case["local_leg"],
            "predicted_gap_y_top":round(slope*e.upper+intercept,1),
            "predicted_gap_y_bottom":round(slope*e.lower+intercept,1)})
    return {"fit":metrics,"same_close_bearish_inversions":len(gaps),
            "within_local_leg":sum(x["triplet_inside_local_leg"] for x in gaps),
            "gap_observations":gaps}

def build():
    paths={sym:DATA.with_name(sym+"_1m_sample.csv") for sym in ("NQ","MNQ","ES")}
    rows={sym:load(path) for sym,path in paths.items()}
    results={}
    for name,c in CASES.items():
        start=datetime.fromisoformat(c["day"]+"T"+c["start"]).replace(tzinfo=NY)
        end=datetime.fromisoformat(c["day"]+"T"+c["end"]).replace(tzinfo=NY)
        results[name]={"case":c,"symbols":{sym:review([data[start+i*MIN] for i in range(int((end-start).total_seconds()//60)+1)],c) for sym,data in rows.items()}}
    return {"source_id":"IzV6U0RjU7k","source_hashes":{sym:sha256(path.read_bytes()).hexdigest() for sym,path in paths.items()},
            "frame_hashes":{str(n):sha256((FRAMES/f"full_{n}.jpg").read_bytes()).hexdigest() for n in (1059,1062,1065,1074,1176)},
            "cases":results,"manual_pixel_approximation":True,"local_leg_is_engineering_sensitivity":True,
            "exact_feed_verified":False,"source_path_rule_adjudicated":False,
            "definitive_ifvg_rule_confirmed":False,"raw_prices_published":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    r=build()
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
