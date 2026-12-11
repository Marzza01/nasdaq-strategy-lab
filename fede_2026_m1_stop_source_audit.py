"""M1 illustrated bracket comparison; no inferred stop rule or fill."""
from datetime import datetime
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,aggregate
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs,detect_ifvg_events
from fede_2026_m1_poi_target_crosscheck import SAMPLES
from fede_2026_source_example_path_crosscheck import fit

PUBLIC=ROOT/"reports/fede_2026_m1_stop_source_section280_2026-12-10.json"
CUT=933

def review(bars):
    if len(bars)!=CUT:raise ValueError("Exact completed decision prefix required")
    from datetime import timedelta
    if bars[0]["timestamp"]!=datetime(2026,8,16,18,tzinfo=NY) or any(
        b["timestamp"]!=bars[0]["timestamp"]+i*timedelta(minutes=1) for i,b in enumerate(bars)):
        raise ValueError("Invalid source case chronology")
    # Previous manual screen readings only; exclude 09:33 candle from fit.
    sample=SAMPLES["1182"];pixels=sample["closes"];marks=sample["marks"]
    lookup={b["timestamp"].astimezone(NY).strftime("%H:%M"):b for b in bars[900:]}
    clocks=[k for k in pixels if k in lookup]
    if clocks!=[f"09:{i}" for i in range(25,33)]:raise ValueError("Unexpected calibration clocks")
    prices=[lookup[k]["close"] for k in clocks];ys=[pixels[k] for k in clocks]
    quality,m,b=fit(prices,ys)
    if m>=0:raise ValueError("Invalid screen calibration")
    fits=[(m,b)]+[fit(prices[:j]+prices[j+1:],ys[:j]+ys[j+1:])[1:] for j in range(len(prices))]
    refs={f"high_09:{i}":bars[900+i]["high"] for i in (10,26,27,30,31,32)}
    refs["opening_to_cut_high"]=max(x["high"] for x in bars[930:])
    gap=next(g for g in detect_fvgs(aggregate(bars[:930],30),30) if g.created_index==29 and g.direction==-1)
    refs.update(poi_lower=gap.lower,poi_upper=gap.upper)
    inv=[e for e in detect_ifvg_events(bars,1) if e.signal_direction==-1 and e.inverted_index==932]
    for e in inv:
        refs[f"ifvg_{e.created_index}_upper"]=e.upper
        refs[f"ifvg_{e.created_index}_formation_high"]=bars[e.created_index]["high"]
        refs[f"ifvg_{e.created_index}_triplet_high"]=max(x["high"] for x in bars[e.created_index-2:e.created_index+1])
    def delta(mark,ref):
        vals=[(marks[mark]-b)/m-ref for m,b in fits]
        return dict(offset_points=round(vals[0],3),leave_one_out_min=round(min(vals),3),
            leave_one_out_max=round(max(vals),3),
            strictly_above_all_fits=min(vals)>0,strictly_below_all_fits=max(vals)<0)
    return dict(calibration=quality,calibration_clocks=clocks,
        stop_offsets={k:delta("tool_stop",v) for k,v in refs.items()},
        entry_vs_trigger_close=delta("tool_entry",bars[-1]["close"]),
        target_vs_local_low=delta("tool_target",bars[889]["low"]),
        drawn_gross_reward_risk=round((marks["tool_target"]-marks["tool_entry"])/(marks["tool_entry"]-marks["tool_stop"]),6),
        source_stop_selected=None,source_target_selected=None,exact_price_certified=False)

def build():
    prior=ROOT/"reports/fede_2026_m1_poi_target_crosscheck_2026-12-08.json"
    transcript=ROOT/"FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md"
    historical=ROOT/"FEDE_DAY13_DAY22_DAY26_LIQUIDITY_HIERARCHY_CROSSCHECK_2026-12-05.md"
    day17=ROOT/"Fede/Research_Package_v14/Docs Modelo de Fede/Fede_Day17_Stop_Loss_Take_Profit_Source_Review_v2_2026-12-07.md"
    start=datetime(2026,8,16,18,tzinfo=NY);results={};archive_hashes={}
    for sym in ("NQ","MNQ"):
        path=DATA.with_name(sym+"_1m_sample.csv")
        bars=contiguous(load(path),start,CUT)
        if bars is None:raise ValueError("Missing prefix")
        results[sym]=review(bars)
        archive_hashes[sym]=sha256(path.read_bytes()).hexdigest()
    return dict(source_id="IzV6U0RjU7k",frame_offset_seconds=1182,
        reused_manual_screen_samples=True,new_visual_inspection=False,case_date="2026-08-17",
        cut_ny="09:33",input_hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (prior,transcript,historical,day17)},
        archive_hashes=archive_hashes,narrated_example_gross_rr=1.3,
        drawing_and_narration_equivalence_confirmed=False,leave_one_out_not_confidence_interval=True,
        symbols=results,historical_daily_definition={"internal":"daily_fvg","external":"daily_high_low",
            "scope":"historical_2025_only","transferred_to_2026":False},
        historical_stop_alternatives=["relevant_swing","ifvg_candle","poi_boundary"],
        definitive_2026_stop_selector=None,definitive_2026_dol_selector=None,
        source_fixed_rr=None,source_certified=False,feed_authenticated=False,raw_prices_published=False,
        execution_authorized=False,trade_signal=False)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    for s,x in r["symbols"].items():
        print(s,json.dumps(x,indent=2))
