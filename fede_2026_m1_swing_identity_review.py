"""M1 candidate swing identity and chronology, not source selection."""
from datetime import datetime
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,MIN
from fede_2026_source_schedule import NY
from fede_2026_asia_pm_structure_context import pivots
from fede_2026_ifvg import detect_ifvg_events,detect_fvgs
from fede_2026_source_example_path_crosscheck import FRAMES

PUBLIC=ROOT/"reports/fede_2026_m1_swing_identity_review_2026-12-09.json"
CUT=933

def inspect(bars):
    if len(bars)!=CUT:raise ValueError("Require complete bounded decision prefix")
    origin=bars[0]["timestamp"]
    def clk(i):return (origin+i*MIN).astimezone(NY).strftime("%H:%M") if i is not None else None
    refs={w:pivots(bars,1,w,origin) for w in (1,2)}
    events=[e for e in detect_ifvg_events(bars,1) if e.signal_direction==-1 and e.inverted_index==CUT-1]
    if [e.created_index for e in events]!=[926,931]:raise ValueError("Unexpected historical comparators")
    candidates=[]
    for i in (910,927,930):
        px=bars[i]["high"]
        breaches=[j for j in range(i+1,CUT) if bars[j]["high"]>px]
        if not breaches:raise ValueError("Expected breach absent")
        first=breaches[0]
        known={str(w):[clk(r["available"]) for r in rr if r["side"]==1 and r["pivot"]==i] for w,rr in refs.items()}
        prior={str(w):any(r["side"]==1 and r["pivot"]==i and r["available"]<=first for r in rr) for w,rr in refs.items()}
        def relation(e,j):
            return "formed_before" if e.created_index<j else "formed_on_breach_bar" if e.created_index==j else "formed_after"
        candidates.append({"reference_bar":clk(i),"first_strict_breach":clk(first),
            "all_observed_breach_bars":[clk(j) for j in breaches],
            "pivot_confirmation":known,"confirmed_by_breach_bar_start":prior,
            "completed_bar_extreme_available":clk(i+1),
            "historical_inversions_vs_first_breach":[{"formation_bar":clk(e.created_index),"formation_available":clk(e.created_index+1),
                  "relation":relation(e,first),"first_strict_close_bar":clk(e.inverted_index)} for e in events],
            "source_selected":None})
    # Separate post-sweep formation from an alternative later breach of an already-breached level.
    return {"references":candidates,"both_comparators_formed_before_any_single_candidate_first_breach":
        any(all(x["relation"]=="formed_before" for x in r["historical_inversions_vs_first_breach"]) for r in candidates),
        "opening_0930_high_confirmed_pivot_before_0931":any(candidates[-1]["confirmed_by_breach_bar_start"].values())}

def build():
    paths={sym:DATA.with_name(sym+"_1m_sample.csv") for sym in ("NQ","MNQ")}
    start=datetime(2026,8,16,18,tzinfo=NY)
    symbols={}
    for sym,p in paths.items():
        b=contiguous(load(p),start,CUT)
        if b is None:raise ValueError("Missing prefix")
        symbols[sym]=inspect(b)
    doc=ROOT/"Fede/Research_Package_v14/Docs Modelo de Fede"
    evidence=[ROOT/"reports/fede_day28_pre_sweep_path_visual_review_2026-12-09.json",
              ROOT/"reports/fede_2026_m1_poi_target_crosscheck_2026-12-08.json",
              doc/"Fede_Day09_Structure_Breaks_Source_Review_v1_2026-12-07.md",
              doc/"Fede_Day12_Liquidity_Source_Review_v1_2026-12-07.md",
              doc/"Fede_Day26_SMT_Source_Review_v1_2026-12-07.md",
              doc/"Fede_Day32_Internal_External_Liquidity_Source_Review_v1_2026-12-07.md"]
    return {"source_id":"IzV6U0RjU7k","case_date":"2026-08-17","symbols":symbols,
      "source_frame_hashes":{str(i):sha256((FRAMES/f"full_{i}.jpg").read_bytes()).hexdigest() for i in (1176,1177,1178,1179,1180,1181,1182)},
      "input_hashes":{**{p.name:sha256(p.read_bytes()).hexdigest() for p in evidence},**{k:sha256(v.read_bytes()).hexdigest() for k,v in paths.items()}},
      "source_visual":{"1179":"cursor at 09:27 high area; not a labeled selected swing","1177_1178":"cursor moving across chart; no selected approach start",
        "1180_1181_1182":"position tool edited across successive frames; not execution",
        "target_line_0849":"previously matched; not proof of approach origin"},
      "historical_scope":{"day28":"single/two marked gap examples, pre-sweep approach relevant",
         "day9":"historical close and displacement for BOS; no quantified swing selection",
         "day12":"historical pools include swing, equal highs/lows, range and trendline",
         "day26":"historical protected high contextual SMT, not every swing",
         "day32":"daily IRL/ERL distinction; no universal pivot selection"},
      "source_sweep_selected":None,"source_leg_selected":None,"source_trigger_selected":None,
      "strict_pre_sweep_rule_transfer_authorized":False,"source_2026_ifvg_rule_confirmed":False,
      "raw_prices_published":False,"signals":0,"backtest_trades":0,"execution_authorized":False}

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r["symbols"],indent=2))
