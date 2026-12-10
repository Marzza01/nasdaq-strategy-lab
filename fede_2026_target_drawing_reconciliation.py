"""Documentary target drawing states, never source-confirmed orders."""
from hashlib import sha256
from pathlib import Path
from math import isfinite
import json
from fede_2026_asia_pm_candidates import ROOT
from fede_2026_source_example_path_crosscheck import FRAMES

PUBLIC=ROOT/"reports/fede_2026_target_drawing_reconciliation_2026-12-09.json"
# Manual readings in the 2104x1184 displayed images; y increases down.
# None means no numerical tool label observed, not a zero-distance order.
STATES={
 "M1":[(1176,-1,959,983,None,None,None),(1182,-1,933,956,25.25,48.5,1.92),
       (1188,-1,1062,956,25.25,34.25,1.36)],
 "M2":[(1071,-1,885,894,39,92.25,2.37),(1081,-1,999,1015,37,94.25,2.55)],
 "M3":[(915,1,364,562,32.25,32.25,1.0),(928,1,367,362,None,None,None)]}
EXTRA=(1053,1069,895,1167,850)
def relation(side,line_y,tool_y,tolerance=2):
    if type(side) is not int or side not in (-1,1):
        raise ValueError("Direction must be +/-1")
    for v in (line_y,tool_y,tolerance):
        if type(v) not in (float,int) or not isfinite(v) or v<0:raise ValueError("Invalid screen geometry")
    delta=side*(line_y-tool_y)
    return "approximately_aligned" if abs(delta)<=tolerance else "beyond_line" if delta>0 else "before_line"

def snapshot(row):
    frame,side,line_y,tool_y,stop,reward,displayed=row
    if (stop is None)!=(reward is None) or (stop is None)!=(displayed is None):
        raise ValueError("Incomplete displayed bracket")
    if stop is not None and (stop<=0 or reward<=0 or abs(reward/stop-displayed)>.0051):
        raise ValueError("Inconsistent displayed ratio")
    return {"frame":frame,"native_chart_seconds":30 if frame in (915,928) else 60,
      "side":side,"line_y":line_y,"tool_target_y":tool_y,
      "tool_target_relation":relation(side,line_y,tool_y),
      "stop_distance_points_displayed":stop,"reward_distance_points_displayed":reward,
      "rrr_displayed":displayed,"rrr_calculated":round(reward/stop,6) if stop else None,
      "actual_order":None,"actual_fill":None}

def build():
    names={m:f"fede_2026_{m.lower()}_poi_target_crosscheck_2026-12-08.json" for m in STATES}
    reports={m:json.loads((ROOT/"reports"/n).read_text(encoding="utf-8")) for m,n in names.items()}
    assert all(r["source_id"]=="IzV6U0RjU7k" for r in reports.values())
    assert all(not r["source_execution_verified"] for r in reports.values())
    local={}
    for m,r in reports.items():
        syms={}
        for sym in ("NQ","MNQ"):
            x=r["symbols"][sym]
            keys=("upper_reference","swept_low") if m=="M3" else ("target","intermediate") if m=="M2" else ("target",)
            syms[sym]={k:x[k] for k in keys}
        local[m]=syms
    # Convert one-minute touch bar start to the availability of its completed OHLC.
    # This is not an intrabar touch timestamp or an execution.
    from datetime import datetime,timedelta
    def complete(hhmm):
        return (datetime.strptime(hhmm,"%H:%M")+timedelta(minutes=1)).strftime("%H:%M")
    hits={"M1":complete(local["M1"]["MNQ"]["target"]["first_later_touch"]),
          "M2_final":complete(local["M2"]["MNQ"]["target"]["first_hit_after_decision"]),
          "M2_intermediate":complete(local["M2"]["MNQ"]["intermediate"]["first_hit_after_decision"]),
          "M3_upper":complete(local["M3"]["MNQ"]["upper_reference"]["first_touch_after_cut"])}
    states={m:[snapshot(x) for x in seq] for m,seq in STATES.items()}
    frames=sorted(set(EXTRA)|{x[0] for seq in STATES.values() for x in seq})
    hashes={str(f):sha256((FRAMES/f"full_{f}.jpg").read_bytes()).hexdigest() for f in frames}
    # Existing report tf=1 in M3 895/915 refers to sampling completed 1m
    # closes from 30s images, not the native source chart timeframe.
    assert reports["M3"]["manual_screen_samples"]["915"]["tf"]==1
    return {"source_id":"IzV6U0RjU7k","source_scope":"definitive_2026_research",
      "input_report_hashes":{n:sha256((ROOT/"reports"/n).read_bytes()).hexdigest() for n in names.values()},
      "frame_hashes":hashes,"sample_count":len(frames),"drawing_states":states,
      "local_reference_geometry":local,"local_touch_available_at_ny":hits,
      "local_touch_is_tool_target_fill":False,
      "role_review":{
        "M1":{"date":reports["M1"]["case_date"],"contextual_dol":None,"source_intermediate":None,
          "illustrated_final_reference":"08:49 1m low","exact_selected_tp_at_decision":None,
          "tool_target_changes_side_of_line":True,"strict_ifvg_available_at_ny":"09:33"},
        "M2":{"date":reports["M2"]["case_date"],"contextual_dol":None,
          "illustrated_final_reference":"07:45 5m low","illustrated_intermediate":"09:42 1m low",
          "exact_selected_tp_at_decision":None,"exact_selected_intermediate_at_decision":None,
          "intermediate_annotation_after_initial_drawing":True,"strict_ifvg_available_at_ny":"09:47",
          "break_even_acknowledged":None},
        "M3":{"date":reports["M3"]["case_date"],"contextual_dol":None,"source_intermediate":None,
          "illustrated_upper_reference":"09:48 1m high candidate","exact_selected_tp_at_decision":None,
          "narrated_destination":"unreached POIs/FVGs","upper_line_equals_selected_native_fvg":None,
          "source_30s_trigger_available_at":None,"native_chart_seconds":30,
          "calibration_sample_seconds":60,"drawing_visible_after_upper_line_reach":True}},
      "daily_dol_mandatory_2026":None,"source_target_ranking_confirmed":False,
      "all_source_decision_time_assertions":None,"actual_orders_verified":False,
      "source_2026_execution_rule_confirmed":False,"signals":0,"backtest_trades":0,"execution_authorized":False}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
