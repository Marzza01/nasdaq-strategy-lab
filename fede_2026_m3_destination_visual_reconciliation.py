"""Retrospective M3 destination annotation crosscheck; no ex-ante adjudication."""
from datetime import datetime
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,aggregate,MIN
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs
from fede_2026_source_example_path_crosscheck import fit
from fede_2026_m3_destination_poi_review import observe

PUBLIC=ROOT/"reports/fede_2026_m3_destination_visual_reconciliation_2026-12-09.json"
FRAMES=ROOT/"data/derived/fede_full_session/m3_destination_visual"
SAMPLES={898:"30s, lower reaction zone and narrow rectangle; upper destination line not visible in sampled viewport",
900:"30s, lower sweep and recovery; upper destination line not visible",
903:"30s chart title, 3m button selected during switch; upper line visible",
904:"30s chart still displayed during switch",
905:"3m title and replay, selected horizontal line near upper part of candidate gap",
906:"3m, selected line being adjusted",
907:"3m, diagonal intermediate edit from lower endpoint to earlier upper endpoint",
908:"3m, horizontal line adjusted to high of third candle; rising wick already beyond line",
909:"3m chart with interval dialog 1 minute",
910:"3m chart title with 1m selected, line retained in rescaled viewport",
911:"1m title, line retained",
912:"1m title with 30s selected during switch, line retained",
920:"30s, position drawing 35 points reward, 58.25 stop, 0.60 RRR",
923:"30s, drawing retained after adjustment",
925:"30s, position drawing 35 points reward, 41.50 stop, 0.84 RRR",
930:"15m chart, lower marked FVG and retained position drawing",
934:"15m chart, lower marked FVG and retained position drawing",
938:"3m chart, lower FVG rectangle selected"}
# At 905/908 the chart viewport and eight completed 3m bodies match.
# y readings approximate, no price-axis label authentication.
CLOSE_Y=[310,117,188,204,155,493,549,858]
MARKS={"initial_line_y":309,"adjusted_line_y":398,"third_high_y":398,"later_rising_wick_y":394}

def local(bars):
    if len(bars)!=125:raise ValueError("Expected 125 minute case prefix")
    agg=aggregate(bars[:114],3)
    f,m,c=fit([agg[i]["close"] for i in range(30,38)],CLOSE_Y)
    g=next((g for g in detect_fvgs(agg,3) if g.created_index==36 and g.direction==-1),None)
    out={"fit":f,"candidate_exists":g is not None,"candidate":None}
    if g is None:return out
    formed=bars[0]["timestamp"]+111*MIN
    cut=bars[0]["timestamp"]+115*MIN
    end=bars[0]["timestamp"]+125*MIN
    def labels(obs):
        return {k:datetime.fromisoformat(v).astimezone(NY).strftime("%H:%M") if v else None for k,v in obs.items()}
    out["candidate"]={"formed_ny":"09:51","triplet_start_ny":["09:42","09:45","09:48"],
       "projected_lower_edge_y":round(m*g.lower+c,3),"projected_upper_edge_y":round(m*g.upper+c,3),
       "adjusted_line_minus_lower_points":round((MARKS["adjusted_line_y"]-c)/m-g.lower,3),
       "initial_line_minus_upper_points":round((MARKS["initial_line_y"]-c)/m-g.upper,3),
       "minute_high_equals_lower_edge":bars[108]["high"]==g.lower,
       "through_context_cut":labels(observe(bars,g.lower,g.upper,1,formed,cut)),
       "after_context_cut":labels(observe(bars,g.lower,g.upper,1,cut,end))}
    return out

def build():
    paths={sym:DATA.with_name(sym+"_1m_sample.csv") for sym in ("NQ","MNQ","ES")}
    start=datetime(2026,8,20,8,tzinfo=NY)
    syms={}
    for sym,p in paths.items():
        bars=contiguous(load(p),start,125)
        if bars is None:raise ValueError("Incomplete case minutes")
        syms[sym]=local(bars)
    names=("fede_2026_m3_destination_poi_review_2026-12-09.json","fede_2026_target_drawing_reconciliation_2026-12-09.json")
    return {"source_id":"IzV6U0RjU7k","case_date":"2026-08-20","sample_count":len(SAMPLES),
       "frames":[{"offset_seconds":n,"sha256":sha256((FRAMES/f"frame_{n}.jpg").read_bytes()).hexdigest(),"observation":v} for n,v in sorted(SAMPLES.items())],
       "source_report_hashes":{n:sha256((ROOT/"reports"/n).read_bytes()).hexdigest() for n in names},
       "input_hashes":{k:sha256(p.read_bytes()).hexdigest() for k,p in paths.items()},
       "manual_screen_close_y":CLOSE_Y,"manual_screen_marks":MARKS,"symbols":syms,
       "native_3m_view_confirmed":True,"line_adjustment_on_3m_confirmed":True,
       "adjusted_line_near_candidate_lower_edge_visually_supported":True,
       "later_wick_beyond_adjusted_line_visible":True,"source_zone_identity_authenticated":False,
       "source_destination_selected_at_decision":None,"source_tp_selected_at_decision":None,
       "source_trigger_selected_at_decision":None,"native_30s_data_verified":False,
       "source_mandatory_3m_destination_confirmed":False,"audio_independently_verified":False,
       "actual_orders_verified":False,"source_2026_rule_confirmed":False,"raw_prices_published":False,
       "signals":0,"backtest_trades":0,"execution_authorized":False}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
