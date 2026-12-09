"""Retrospective M2 screen chronology; never a trigger selection or trade."""
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT
from fede_2026_source_example_path_crosscheck import FRAMES
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026,IFVG_RULE_STATUS_FOR_DEFINITIVE_2026

PUBLIC=ROOT/"reports/fede_2026_m2_ifvg_annotation_sequence_2026-12-09.json"
DOCS=ROOT/"Fede/Research_Package_v14/Docs Modelo de Fede"
# Manual observations on 2104x1184 displayed images. Pixel y increases downward.
# No exact price axis. Different zoom/pan between 1060, 1063, 1066.
# "body_beyond_visible" is not a certified completed candle or accepted entry.
SAMPLES=[
 (1057,None,None,None,False,False,"09:44","last small bar/mark beginning near 09:45; no narrow drawing"),
 (1058,None,None,None,False,False,"09:45","wick and small bearish body visible; no narrow drawing"),
 (1060,685,619,706,False,False,"09:45","rectangle selected; narrow lower edge and wick visible"),
 (1063,628,563,649,True,False,"09:45","IFVG text visible; no later bearish body"),
 (1066,596,570,604,False,False,"09:45","zoom changed; narrow rectangle retained, label no longer legible"),
 (1069,596,570,604,False,False,"09:45","no position tool; wick extends below zone"),
 (1070,596,570,None,False,True,"09:45","short drawing selected; entry line near y604; wick tip partly covered"),
 (1071,596,570,None,False,True,"09:45","short tool still present, 92.25 target/39 stop; same candle state"),
 (1072,596,599,622,False,True,"09:46","new bearish body extends slightly below zone; next small mark visible"),
 (1073,596,None,None,False,True,"09:47","subsequent candle visible; overlay obscures precise body/edge measurement"),
]

def classify(edge,body,wick,tolerance=2):
    """Only describe a bearish crossing in screenshot coordinates.

    Tolerance is approximate screen-reading uncertainty, not a price buffer.
    No inference of exact feed, candle closure, eligibility or wick timing.
    """
    if tolerance<0:raise ValueError("Negative tolerance")
    if edge is None or body is None:return "unmeasured"
    if wick is not None and wick<body:raise ValueError("Wick above body end in bearish example")
    if body>edge+tolerance:return "body_beyond_visible"
    if body<edge-tolerance:
        if wick is None:return "body_above_wick_obscured"
        if wick>edge+tolerance:return "wick_beyond_body_above"
        if wick<edge-tolerance:return "no_visible_far_edge_crossing"
    return "edge_ambiguous"

def summarize(samples):
    if not samples or any(a["video_offset"]>=b["video_offset"] for a,b in zip(samples,samples[1:])):
        raise ValueError("Samples must be strictly ordered")
    def first(key,value=True):
        return next((x["video_offset"] for x in samples if x[key]==value),None)
    label=first("ifvg_label_visible")
    drawing=first("position_drawing_visible")
    body=first("geometry","body_beyond_visible")
    wick=first("geometry","wick_beyond_body_above")
    if None in (label,drawing,body,wick):raise ValueError("Incomplete discriminating sample")
    draw=next(x for x in samples if x["video_offset"]==drawing)
    if not wick<=label<drawing<body or draw["geometry"]!="body_above_wick_obscured":
        raise ValueError("Observation sequence requires re-review")
    return {"first_sample_with_measured_wick_beyond":wick,
        "first_sample_with_ifvg_label":label,"first_sample_with_position_drawing":drawing,
        "first_sample_with_visible_body_beyond":body,
        "drawing_visible_before_body_beyond":True,"ifvg_label_visible_before_body_beyond":True,
        "actual_first_label_or_drawing_time_known":False,
        "first_accepted_trigger_known":False,"wick_only_execution_confirmed":False,
        "universal_body_close_confirmed":False}

def build():
    if IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026 or IFVG_RULE_STATUS_FOR_DEFINITIVE_2026!="unresolved_body_vs_wick":
        raise ValueError("Source status changed; review required")
    paths=[DOCS/"Fede_IFVG_2026_M2_Sequence_Review_v1_2026-12-08.md",
           DOCS/"Fede_IFVG_2026_M1_Sequence_Review_v1_2026-12-08.md",
           DOCS/"Fede_IFVG_2026_M3_Sequence_Review_v1_2026-12-08.md",
           DOCS/"Fede_Day28_IFVG_Source_Review_v1_2026-12-07.md",
           ROOT/"FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md",
           ROOT/"reports/fede_2026_m2_poi_target_crosscheck_2026-12-08.json"]
    samples=[]
    for sec,edge,body,wick,label,draw,bar,note in SAMPLES:
        frame=FRAMES/f"full_{sec}.jpg"
        samples.append({"video_offset":sec,"sha256":sha256(frame.read_bytes()).hexdigest(),
          "approx_lower_edge_y":edge,"approx_bearish_body_end_y":body,"approx_low_wick_y":wick,
          "geometry":classify(edge,body,wick),"ifvg_label_visible":label,
          "position_drawing_visible":draw,"rightmost_chart_area":bar,"note":note})
    return {"source_id":"IzV6U0RjU7k","case_date":"2026-08-19","display_width":2104,"display_height":1184,
      "screen_tolerance_pixels":2,"samples":samples,"summary":summarize(samples),
      "input_hashes":{p.name:sha256(p.read_bytes()).hexdigest() for p in paths},
      "source_scope":{"historical_day28":"body_close_ASR_supported_visual_pending",
        "definitive_M1":"entry_at_candle_close_narrated_exact_gap_unresolved",
        "definitive_M2":"IFVG_label_and_short_drawing_before_visible_body_beyond",
        "definitive_M3":"retrospective_30s_drawing_original_subminute_unavailable"},
      "narration_refs":{"M2":"17:35;17:51","M1":"19:46","historical":"02:44-02:49;12:03-12:10;13:19-13:24"},
      "source_status":IFVG_RULE_STATUS_FOR_DEFINITIVE_2026,"earlier_body_only_drawing_interpretation_superseded":True,
      "source_order_records_available":False,"raw_prices_published":False,"signals":0,"backtest_trades":0,"execution_authorized":False}

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r["summary"],indent=2))
