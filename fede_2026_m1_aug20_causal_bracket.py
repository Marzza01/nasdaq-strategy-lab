"""Second M1 illustration, calibration confined to completed decision prefix."""
from fractions import Fraction
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,MIN,load,contiguous
from fede_2026_aug20_short_m3_chronology import ORIGIN,CLOSE_Y,MARKS
from fede_2026_source_example_path_crosscheck import fit
from fede_2026_ifvg import detect_ifvg_events

PUBLIC=ROOT/"reports/fede_2026_m1_aug20_causal_bracket_section287_2026-12-10.json"
CUT=941
# Frame 995 directly inspected at 1920x1080; approximate integer pixel reads.
# Frame 980 readings from earlier report; use ONLY completed candles 35-40.
SAMPLES={980:({m:CLOSE_Y[m] for m in range(35,41)},dict(stop=MARKS["stop"],entry=MARKS["entry"],target=MARKS["target_980"],upper=MARKS["gap_top"],lower=MARKS["gap_bottom"]),324),
995:({35:339,36:339,37:354,38:370,39:366,40:479},dict(stop=283,entry=479,target=729,upper=375,lower=435),323)}

def inspect(bars):
    if len(bars)!=CUT or any(b["timestamp"]!=ORIGIN+i*MIN for i,b in enumerate(bars)):
        raise ValueError("Exact causal prefix required")
    inv=[e for e in detect_ifvg_events(bars,1) if e.signal_direction==-1 and e.inverted_index==CUT-1]
    out={}
    for n,(reads,marks,target_ticks) in SAMPLES.items():
        if any(900+m>=CUT for m in reads):raise ValueError("Future calibration bar")
        ps=[bars[900+m]["close"] for m in reads];ys=list(reads.values())
        quality,slope,intercept=fit(ps,ys)
        fits=[(slope,intercept)]+[fit(ps[:j]+ps[j+1:],ys[:j]+ys[j+1:])[1:] for j in range(len(ps))]
        if any(s>=0 for s,b in fits):
            out[str(n)]=dict(calibration=quality,usable_negative_slope=False)
            continue
        def delta(key,px):
            ds=[(marks[key]-b)/s-px for s,b in fits]
            return dict(offset_points=round(ds[0],3),loo_min=round(min(ds),3),loo_max=round(max(ds),3),
                above_all=min(ds)>0,below_all=max(ds)<0)
        stop_refs={f"high_09:{m:02d}":bars[900+m]["high"] for m in (31,35,36,37,38,39,40)}
        stop_refs["opening_to_cut_high"]=max(x["high"] for x in bars[930:])
        for e in inv:
            stop_refs[f"gap_{e.created_index}_upper"]=e.upper
            stop_refs[f"gap_{e.created_index}_triplet_high"]=max(x["high"] for x in bars[e.created_index-2:e.created_index+1])
        out[str(n)]=dict(calibration=quality,usable_negative_slope=True,calibration_minutes=list(reads),
            stop_offsets={k:delta("stop",v) for k,v in stop_refs.items()},
            entry_offset=delta("entry",bars[-1]["close"]),
            gap_edge_offsets=[dict(formation_minute=e.created_index-900,upper=delta("upper",e.upper),lower=delta("lower",e.lower)) for e in inv],
            displayed_stop_ticks=255,displayed_target_ticks=target_ticks,
            exact_displayed_reward_risk=str(Fraction(target_ticks,255)),
            pixel_implied_stop_distance_points=round((marks["stop"]-marks["entry"])/slope,3),
            pixel_implied_target_distance_points=round((marks["entry"]-marks["target"])/slope,3))
    return dict(strict_close_candidate_count=len(inv),formation_minutes=[e.created_index-900 for e in inv],
        samples=out,source_selected_stop=None,source_selected_gap=None,actual_entry_verified=False)

def build():
    reports=ROOT/"reports"
    old=reports/"fede_2026_aug20_short_m3_chronology_2026-12-10.json"
    label=reports/"fede_2026_aug20_illustration_label_section204_2026-12-10.json"
    prev=reports/"fede_2026_m1_bracket_visual_section281_2026-12-10.json"
    meta=json.loads(label.read_text(encoding="utf-8"))
    hashes={str(n):sha256((ROOT/"data/derived/fede_full_session"/folder/f"frame_{n}.jpg").read_bytes()).hexdigest() for n,folder in ((980,"htf_source_review_192"),(989,"aug20_label_204"),(995,"aug20_label_204"))}
    if any(hashes[str(r["second"])]!=r["sha256"] for r in meta["frames"] if str(r["second"]) in hashes):
        raise ValueError("Frame identity mismatch")
    result={};inputs={}
    for sym in ("NQ","MNQ","ES"):
        p=DATA.with_name(sym+"_1m_sample.csv");inputs[sym]=sha256(p.read_bytes()).hexdigest()
        if inputs[sym]!=json.loads(old.read_text(encoding="utf-8"))["input_hashes"][sym]:raise ValueError("Archive identity changed")
        bars=contiguous(load(p),ORIGIN,CUT)
        if bars is None:raise ValueError("Missing prefix")
        result[sym]=inspect(bars)
    return dict(source_id="IzV6U0RjU7k",case_date="2026-08-20",cut_ny="09:41",completed_minutes=CUT,
        frame_hashes=hashes,prior_report_hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (old,label,prev)},
        input_hashes=inputs,symbols=result,aug17_last_drawing_stop_ticks=101,aug20_last_drawing_stop_ticks=255,
        separate_market_dates_same_video=True,retrospective_illustrations_not_prospective_decisions=True,
        calibration_excludes_future_bars=True,manual_pixels_approximate=True,loo_not_confidence_interval=True,
        exact_feed_certified=False,source_fixed_stop=None,source_fixed_rr=None,source_assertions_added=0,
        raw_prices_published=False,execution_authorized=False,trade_signal=False)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    for s,x in r["symbols"].items():
        print(s, x["strict_close_candidate_count"])
        for n,y in x["samples"].items():
            print(n,y["calibration"],y.get("entry_offset"),y.get("stop_offsets",{}).get("opening_to_cut_high"),y.get("pixel_implied_stop_distance_points"),y.get("pixel_implied_target_distance_points"))
