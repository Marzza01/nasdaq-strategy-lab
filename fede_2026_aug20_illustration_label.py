"""Retrospective source illustration label, deliberately not opportunity adjudication."""
import json
from pathlib import Path
from hashlib import sha256
from fede_2026_asia_pm_candidates import ROOT
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026

PUBLIC=ROOT/"reports/fede_2026_aug20_illustration_label_section204_2026-12-10.json"
CAP=ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt"
V="fede_2026_htf_primary_visual_reinspection_2026-12-10.json"
C="fede_2026_aug20_short_m3_chronology_2026-12-10.json"
S="fede_2026_aug20_session_coexistence_2026-12-10.json"
EXPECTED={
974:"5966c525698fcae157fcb89377f905866c4ce24d47ea43602dbac53dfc175a35",
980:"dc8e1e79b95e99ffccbab0412de1835c54ac914b7ff39ef249d5ca9b2ebfdb69",
982:"45bdc3a0c9180070f57111446323211ba9ba087a83bf63ae3f8ed39b210b5327",
989:"a11be778b008021e3c047450d829216f1d8645b01103e8f7afdfe4a38ffc7bae",
992:"751e53aae498e2eec7304935f625c51bc3e111434d947eb9b816cffdbfeac91e",
995:"bf8122077c5d8ff69586cf1513fdc88bf4e8ba140349c10295a58d317d87ff7f",
1000:"7915dd20edfd6666b7e918decccc2b867d9e9bfe121f19ce59f620a18d962366"}
CAP_HASH="d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e"

def hashfile(p):return sha256(p.read_bytes()).hexdigest()

def summarize(v,c,s,frames,caption_hash):
    if caption_hash!=CAP_HASH or frames!=EXPECTED:raise ValueError("Source review identity mismatch")
    if any(x["source_id"]!="IzV6U0RjU7k" for x in (v,c,s)) or any(x["source_assertions_added"] or x["execution_authorized"] for x in (v,c,s)):
        raise ValueError("Unexpected source promotion")
    if any(v[k] is not None for k in ("aug20_short_source_model","aug20_short_execution")) or any(c[k] is not None for k in ("source_model","source_selected_gap","source_selected_poi","source_actual_execution")) or c["source_prior_opportunity_certified"]:
        raise ValueError("Expected historical unresolved adjudication")
    if any(x["sha256"]!=frames[x["video_offset_seconds"]] for x in v["frames"] if x["video_offset_seconds"] in (974,980,1000)):
        raise ValueError("Prior frame mismatch")
    if IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026:raise ValueError("Unexpected universal rule confirmation")
    candidates=[]
    for sym in ("NQ","MNQ"):
        rows=c["symbols"][sym]["gap_candidates"]
        if len(rows)!=1:raise ValueError("Unexpected local candidate set")
        g=rows[0]
        if (g["formed_bar"],g["wick_observed"],g["strict_close_observed"],g["source_selected"])!=("09:36","09:41","09:41",None):
            raise ValueError("Candidate geometry changed")
        candidates.append({"instrument":sym,"queue_record_ids":g["queue_record_ids"],
          "formed_bar":"09:36","both_comparators_observed":"09:41","source_selected":None})
    drawings=[{"video_second":974,"stop_ticks":255,"target_ticks":317},
              {"video_second":980,"stop_ticks":255,"target_ticks":324},
              {"video_second":995,"stop_ticks":255,"target_ticks":323}]
    return {"source_id":"IzV6U0RjU7k","caption_sha256":caption_hash,
      "frames":[{"second":t,"sha256":h,"newly_extracted":t in (982,989,992,995)} for t,h in sorted(frames.items())],
      "illustration":{"chart_date":"2026-08-20","chart_timeframe_seconds":60,"direction":"bearish",
        "narrated_model_label":"M1","label_scope":"retrospective illustration only; automatic captions plus visible chart continuity",
        "label_caption_seconds":[982,995],"also_described_as_trend_continuation":True,
        "opening_chart_label":"09:30","drawing_left_chart_label":"09:40",
        "ifvg_rectangle_left_chart_label":"09:33","rectangle_left_is_formation_certified":False,
        "chart_timezone_authenticated":False,"feed_authenticated":False,"drawings":drawings,
        "target_changed_during_explanation":True},
      "local_candidate_correspondences":candidates,"local_candidates_discriminate_wick_vs_close":False,
      "source_decision_model":None,"source_selected_gap":None,"source_selected_poi":None,
      "source_actual_execution":None,"source_opportunity_state":None,"source_prior_opportunity_certified":False,
      "m3_prior_entry_eligibility_resolved":False,"universal_ifvg_rule_confirmed":False,
      "source_evidence_scope":"new illustration label only; no decision-time assertions",
      "illustration_labels_added":1,"source_assertions_added":0,"execution_authorized":False,"signals":0,"backtest_trades":0}

def build():
    paths=[ROOT/"reports"/x for x in (V,C,S)]
    v,c,s=[json.loads(p.read_text(encoding="utf-8-sig")) for p in paths]
    frames={}
    for t in EXPECTED:
        d="aug20_label_204" if t in (982,989,992,995) else "htf_source_review_192"
        frames[t]=hashfile(ROOT/"data/derived/fede_full_session"/d/f"frame_{t}.jpg")
    r=summarize(v,c,s,frames,hashfile(CAP))
    r["parent_report_hashes"]={p.name:hashfile(p) for p in paths}
    return r

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
