"""M2 two-candle replay evidence, separate from acceptance or actual fills."""
import json
from hashlib import sha256
from datetime import datetime
from fede_2026_asia_pm_candidates import ROOT,DATA,load,MIN
from fede_2026_source_schedule import NY
from fede_2026_ifvg_discrimination_packet import CAPTION_SHA
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026

PUBLIC=ROOT/"reports/fede_2026_m2_replay_step_section205_2026-12-10.json"
PARENT=ROOT/"reports/fede_2026_ifvg_discrimination_packet_2026-12-10.json"
INTAKE=ROOT/"reports/fede_2026_m3_subminute_intake_2026-12-10.json"
FRAME_HASHES={
"1069":"21b66405e677afeda2e31515070c3163e56f5250880e31b7c9539d1b910fab2e",
"1070":"7d3033847f9cd4daab3fd76c4d0f9f4ac4529a7e9022f2b9f893927794b54bb4",
"1071":"8d2fc2d4655eef1e0885890abaa557393dc5e3a4a6ea99b1a06614a040e4b314",
"1071.5":"3e81294b0b9eaa979bc50ac08988d2d6795f9b049e4b5273e721db03e07a467e",
"1072":"4a2a3b95b2aa705a540a22c959f6ec6b299a80d9312cae30c19ad442dfe8790d",
"1073":"ce966176a3d2fe806948f17a8622e3ca8f3dd7cb5d22b895136fc1a026d4c92b",
"1074":"a3bf44d4d22bbbc658f2b705655fb6d5d440be890e78e71c0e608da91f40229f"}
# Manual approximate readings on 1920x1080 frames, not calibrated market prices.
SCREEN={"lower_edge_y":544,"upper_edge_y":532,"first_body_end_y":519,
        "first_wick_y":551,"drawing_entry_y":551,"drawing_stop_y":440,
        "next_body_end_y":547,"tolerance_each_px":2}
def hashfile(p):return sha256(p.read_bytes()).hexdigest()

def local_compare(bars):
    if len(bars)!=5 or any(b["timestamp"]!=bars[0]["timestamp"]+i*MIN for i,b in enumerate(bars)):
        raise ValueError("Exact consecutive minutes required")
    if bars[0]["timestamp"]!=datetime(2026,8,19,9,42,tzinfo=NY):
        raise ValueError("Wrong local case date")
    a,_,c,d,e=bars;lo=a["high"];hi=c["low"]
    if not lo<hi or not d["low"]<lo<d["close"] or not e["close"]<lo:
        raise ValueError("Expected discriminating geometry")
    return {"formation_bar":"09:44","formation_available":"09:45",
        "wick_bar":"09:45","wick_available":"09:46","strict_close_bar":"09:46","strict_close_available":"09:47",
        "gap_width_ticks":round((hi-lo)*4),"first_wick_below_edge_ticks":round((lo-d["low"])*4),
        "first_close_above_edge_ticks":round((d["close"]-lo)*4),
        "next_close_below_edge_ticks":round((lo-e["close"])*4),
        "source_selected":None}

def summarize(parent,intake,frames,cap_hash,local):
    if cap_hash!=CAPTION_SHA or frames!=FRAME_HASHES:raise ValueError("Source identity mismatch")
    if parent["source_rule_confirmed"] or parent["source_assertions_added"] or parent["execution_authorized"] or IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026:
        raise ValueError("Unexpected source promotion")
    if set(local)!={"NQ","MNQ"} or any(r["source_selected"] is not None for r in local.values()):
        raise ValueError("Unresolved local comparators required")
    rows=parent["cases"]["M2"]["comparator_rows"]
    if len(rows)!=1 or rows[0]["interval_seconds"]!=60:raise ValueError("Parent interval changed")
    if intake["overlapping_inventory_files"] or intake["new_dataset_downloaded"] or intake["source_trigger_adjudicated"]:
        raise ValueError("Expected missing source data")
    s=SCREEN;t=2*s["tolerance_each_px"]
    return {"source_id":"IzV6U0RjU7k","caption_sha256":cap_hash,
      "frame_hashes":frames,"screen_size":[1920,1080],"manual_screen_px":s,
      "screen_differences_px":{"first_body_above_edge":s["lower_edge_y"]-s["first_body_end_y"],
         "first_wick_below_edge":s["first_wick_y"]-s["lower_edge_y"],
         "next_body_below_edge":s["next_body_end_y"]-s["lower_edge_y"],
         "drawing_entry_minus_first_wick":s["drawing_entry_y"]-s["first_wick_y"]},
      "next_body_crossing_robust_to_combined_screen_tolerance":s["next_body_end_y"]-s["lower_edge_y"]>t,
      "visual_observations":{"1069":"wick only; no position drawing","1070":"short drawing at 09:45; stop 156 ticks, target 400 ticks",
         "1071":"same entry line; target adjusted to 369 ticks","1071.5":"additional candle at adjacent one-minute x-position; cursor over step control",
         "1072":"additional candle retained; captions start contextual IFVG entry description",
         "1073":"cursor chart label 09:46; prior drawing retained","1074":"drawing left chart label 09:45; prior line retained"},
      "caption_entry_window_seconds":[1072,1075],"first_sample_with_added_candle_seconds":1071.5,
      "drawing_precedes_added_candle":True,"drawing_anchor_chart_bar":"09:45",
      "local_comparators":local,"source_feed_authenticated":False,"source_clock_authenticated":False,
      "source_first_accepted_trigger":None,"source_first_rejected_trigger":None,"source_actual_execution":None,
      "universal_ifvg_rule_confirmed":False,"source_m3_data_acquired":False,
      "m3_prior_inventory_overlaps":intake["overlapping_inventory_files"],
      "source_assertions_added":0,"execution_authorized":False,"signals":0,"backtest_trades":0}

def build():
    parent=json.loads(PARENT.read_text(encoding="utf-8-sig"));intake=json.loads(INTAKE.read_text(encoding="utf-8-sig"))
    d=ROOT/"data/derived/fede_full_session/ifvg_discrimination_205"
    frames={k:hashfile(d/f"m2_{k}.jpg") for k in FRAME_HASHES}
    local={};hashes={}
    for sym in ("NQ","MNQ"):
        p=DATA.with_name(sym+"_1m_sample.csv");hashes[sym]=hashfile(p);b=load(p)
        start=datetime(2026,8,19,9,42,tzinfo=NY)
        local[sym]=local_compare([b[start+i*MIN] for i in range(5)])
    out=summarize(parent,intake,frames,hashfile(ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt"),local)
    out["input_hashes"]=hashes;out["parent_report_hashes"]={p.name:hashfile(p) for p in (PARENT,INTAKE)}
    return out

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
