"""Pinned crosswalk for Fede's Day26, Day47 and July-2025 protected-swing examples.
Read-only: this module never adjudicates a 2026 case or emits a trading signal.
"""
from pathlib import Path
from hashlib import sha256
import csv, json, re, unicodedata
from fede_ifvg_version_scope import cues, window

ROOT=Path(__file__).resolve().parent
REPORTS=ROOT/"reports"
DAY26_VIDEO=REPORTS/"_source_video_temp/fede_day26_primary_video_1080p.mp4"
DAY26_CAPTION=REPORTS/"_source_caption_temp/l568b_-taTY.es.vtt"
DAY26_VISUAL=REPORTS/"fede_day26_primary_visual_reconciliation_2026-12-09.json"
DAY47_VIDEO=REPORTS/"_source_video_temp/fede_day47_topdown_primary_video_1080p.mp4"
DAY47_CAPTION=REPORTS/"_source_caption_temp/IBQs-wdBQ6g.es.vtt"
DAY47_MANIFEST=REPORTS/"fede_day47_topdown_visual_evidence_2026-12-05/manifest.json"
JULY_VIDEO=REPORTS/"_source_video_temp/fede_2025_checklist_july_video_1080p.mp4"
JULY_CAPTION=REPORTS/"_source_caption_temp/1lyqcNHUeo8.es-orig.vtt"
JULY_VISUAL=REPORTS/"fede_2025_checklist_protected_low_visual_reconciliation_2026-12-09.json"
JULY_REVIEW=REPORTS/"fede_2025_four_step_checklist_primary_review_2026-12-04.json"
PRIMARY=REPORTS/"fede_protected_high_low_primary_review_2026-12-04.json"
QUEUE=REPORTS/"fede_b2026_protected_swing_review_2026-12-03.csv"
PACKET475=REPORTS/"fede_protected_swing_packet_section475_2026-12-13.json"
DAY26_FRAMES=REPORTS/"day26_protected_swing_source_review_2026-12-13/frames"
DAY47_FRAMES=REPORTS/"day47_protected_swing_source_review_2026-12-13/frames"
PUBLIC=REPORTS/"fede_protected_swing_source_crosswalk_section476_2026-12-13.json"
DAY26_TIMES=(930,940,965,990)
DAY47_TIMES=(1219,1230,1245,1260,1275,1290,1305)
EXPECTED={
 "day26_caption":"0d1b233d56cb7f032dd11e59176f2f4f28d9ca9fec425649129f576814e545cb",
 "day26_visual":"6cee47d8367bd1ac6862db5000d789759f8b46fcb6128de1b4846f545a1676e8",
 "day47_caption":"e829a4616883551353ffffda780f61f56008273b049f43e46c09bdef59a5f7a7",
 "day47_manifest":"cbeb7d89cfa7f5e7309c70c38f3edad71691fe0894cf958fdde3f0872b0d4be1",
 "july_caption":"0fcf02f451be7cd2355daedc99e997bd0c51dcad73082025cfeedb9ecab2dee9",
 "july_visual":"d3bdc16bca2e9499218cdd3e8205bc0d3c1212d60bb45172f5d69fe3260a6f58",
 "july_review":"9de3ac3fa9d35108ae6c292e11e9bdb313191b16bbf7513a722ecfc0210523fa",
 "primary":"0b18ce34d23a0c87d1dc79cff3d9f9a15f696d1ebcf831156fead6ee6992ddfa",
 "queue":"1daf4655a56c6144fce49398731237457fd5399f99c960ca7ae24503fad935bc",
 "packet475":"6f35af6c5c6f069cd2c38058d0e034e19e6e1e9fa7f005db1c4d354ed6ad5cf0",
}
DECISION_FIELDS=("htf_direction_evidence","external_liquidity_swing","nq_es_smt_at_external_swing",
 "smt_aligned_with_htf_direction","structure_break_and_poi_fvg_reaction",
 "protected_high_low_and_stop_reference","liquidity_objective_and_smt_expiry",
 "exclude_other_mentor_failed_bos_rule")
REVIEW_FIELDS=("source_frame_reference","source_audio_timestamp","reviewer_rationale")
QUEUE_REF="Day 26 15:31-18:04; Day 47 20:19-21:45"

def digest(path):
 return sha256(Path(path).read_bytes()).hexdigest()

def norm(value):
 value=re.sub(r"<[^>]+>"," ",str(value))
 value="".join(c for c in unicodedata.normalize("NFKD",value).lower() if not unicodedata.combining(c))
 return re.sub(r"\s+"," ",value)

def checked_span(path,start,end,terms):
 text=norm(window(cues(Path(path).read_bytes()),start,end))
 missing=[x for x in terms if norm(x) not in text]
 if missing: raise ValueError(f"Caption anchor missing {Path(path).name} {start}-{end}: {missing}")
 return {"start_seconds":start,"end_seconds":end,"verified_terms":list(terms)}

def frames(folder,times,prefix):
 out=[]
 for t in times:
  p=Path(folder)/f"{prefix}_{t:06d}.jpg"
  if not p.is_file(): raise FileNotFoundError(f"Required reviewed frame missing: {p}")
  out.append({"offset_seconds":t,"file":p.name,"sha256":digest(p)})
 return out

def build():
 for key,path in [
  ("day26_caption",DAY26_CAPTION),("day26_visual",DAY26_VISUAL),
  ("day47_caption",DAY47_CAPTION),("day47_manifest",DAY47_MANIFEST),
  ("july_caption",JULY_CAPTION),("july_visual",JULY_VISUAL),
  ("july_review",JULY_REVIEW),("primary",PRIMARY),("queue",QUEUE),("packet475",PACKET475)]:
  if digest(path)!=EXPECTED[key]: raise ValueError(f"Pinned source changed: {key}")
 manifest=json.loads(DAY47_MANIFEST.read_text(encoding="utf-8"))
 if digest(DAY47_VIDEO)!=manifest["source_video"]["sha256"]: raise ValueError("Day47 video identity mismatch")
 if digest(DAY26_VIDEO)!="8f5b2b78e4d2562b6d8a322f2eff61d49287a3be5c57b8e4c61f77d74f222b4f":
  raise ValueError("Day26 video identity mismatch")
 if digest(JULY_VIDEO)!="04e63ddb3c64a58becdee28c3321cf6fe00a5f92a7ac6dbeb4265b52cc32cfe7":
  raise ValueError("July checklist video identity mismatch")
 day26_high=checked_span(DAY26_CAPTION,930,1001,(
  "smt","a favor de la tendencia","quiebre de estructura a la baja",
  "reaccion a otro fair value gap","protected high","stop loss"))
 day26_expiry=checked_span(DAY26_CAPTION,1032,1085,(
  "despues pasa a ser liquidez","hasta el movimiento que nosotros necesitamos",
  "smts contratendencia","smts a favor"))
 day47_smt=checked_span(DAY47_CAPTION,1219,1306,(
  "favor de la tendencia","no nos dio una entrada","liquidez externa",
  "swing low","liquidez interna","smt con el low de liquidez externa",
  "reaccion al alza antes de continuar bajando"))
 july_positive=checked_span(JULY_CAPTION,900,960,(
  "daily bias","este minimo pasa a estar protegido",
  "reaccion a un frap de 5 minutos","inverse fap en un minuto"))
 july_negative=checked_span(JULY_CAPTION,1290,1330,(
  "este low no me gusta","no esta protegido","toma de liquidez","entraria en una compra"))
 with QUEUE.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
 if len(rows)!=6 or len({x["event_id"] for x in rows})!=6: raise ValueError("Expected six unique pending queue cases")
 refs={x["source_rule_reference"] for x in rows}
 if refs!={QUEUE_REF}: raise ValueError(f"Unexpected rule references: {refs}")
 blank=DECISION_FIELDS+REVIEW_FIELDS
 if any(str(x[k]).strip() for x in rows for k in blank): raise ValueError("Manual queue must remain blank")
 if any(x["review_status"]!="pending" for x in rows): raise ValueError("Manual cases must remain pending")
 primary=json.loads(PRIMARY.read_text(encoding="utf-8"))
 july=json.loads(JULY_REVIEW.read_text(encoding="utf-8"))
 day26_visual=json.loads(DAY26_VISUAL.read_text(encoding="utf-8"))
 july_visual=json.loads(JULY_VISUAL.read_text(encoding="utf-8"))
 manifest_frames={int(x["requested_offset_seconds"]):x for x in july_visual["frames"]}
 day26_frames=frames(DAY26_FRAMES,DAY26_TIMES,"day26")
 day47_frames=frames(DAY47_FRAMES,DAY47_TIMES,"day47")
 july_frames=[]
 for t in (900,937,1315,1318):
  meta=manifest_frames[t]
  july_frames.append({"offset_seconds":t,"sha256":meta["sha256"],"reused_from_existing_visual_review":True})
 packet=json.loads(PACKET475.read_text(encoding="utf-8"))
 if packet["manual_swing_selections"]!=0 or packet["candidate_bridge"]["joined_candidate_records"]!=127:
  raise ValueError("Section475 packet changed scope")
 return {
  "section":476,
  "scope":"read-only source crosswalk for generic rule references in six pending 2026 cases; no case adjudication",
  "sources":{
   "day26_protected_high":{
    "video_id":"l568b_-taTY","title":"SMT","source_version":"historical_2025_day26",
    "video_sha256":digest(DAY26_VIDEO),"caption_sha256":digest(DAY26_CAPTION),
    "caption_type":"YouTube Spanish auto-caption; not independently audio-verified",
    "protected_high_span":day26_high,"smt_expiry_span":day26_expiry,
    "existing_visual_report_sha256":digest(DAY26_VISUAL),
    "new_frames":day26_frames,
    "source_supported":{
     "smt_in_favor_of_htf_trend":True,"bearish_structure_break":True,
     "reaction_from_relevant_poi_fvg":True,"speaker_calls_high_protected":True,
     "stop_preferred_above_high":True,"failed_bos_belongs_to_other_mentor":True,
     "smt_confluence_expires_at_intended_objective":True,
     "smt_level_may_later_become_liquidity":True},
    "not_established":{
     "unique_protected_high_endpoint":True,"exact_stop_buffer":True,
     "universal_swing_selector":True,"symmetric_protected_low":True,
     "protected_swing_invalidation_at_smt_expiry":True,"exact_cross_instrument_pair_alignment":True}
   },
   "day47_smt_hierarchy":{
    "video_id":"IBQs-wdBQ6g","title":"Top-down análisis | Bootcamp Day47",
    "source_version":"historical_2025_day47","video_sha256":digest(DAY47_VIDEO),
    "caption_sha256":digest(DAY47_CAPTION),"caption_type":manifest["source_caption_track"]["provenance"],
    "manifest_sha256":digest(DAY47_MANIFEST),"span":day47_smt,"frames":day47_frames,
    "source_supported":{
     "prefer_smt_aligned_with_higher_timeframe_trend":True,
     "external_liquidity_swing_more_relevant_than_internal_swing":True,
     "smt_is_context_not_guaranteed_entry":True,"no_entry_is_acceptable":True,
     "expected_reaction_is_not_guaranteed":True},
    "visual_limits":{
     "mnq_and_mes_panels_visible":True,"same_timeframe_pairing_proven":False,
     "same_bar_identity_or_synchronized_viewports_proven":False,"exact_ohlc_recovered":False},
    "not_a_protected_high_low_lifecycle_rule":True
   },
   "july_2025_four_step_checklist":{
    "video_id":"1lyqcNHUeo8","title":"The Checklist That Will Make Me Rich",
    "source_version":"historical_2025_july_checklist","video_sha256":digest(JULY_VIDEO),
    "caption_sha256":digest(JULY_CAPTION),"caption_type":"YouTube es-orig caption track; not independently audio-verified",
    "positive_protected_low_span":july_positive,"negative_example_span":july_negative,
    "existing_visual_report_sha256":digest(JULY_VISUAL),"primary_review_sha256":digest(JULY_REVIEW),
    "reopened_frames":july_frames,
    "source_supported":{
     "positive_low_after_liquidity_sweep":True,
     "five_minute_or_higher_fvg_reaction_in_full_setup":True,
     "lower_timeframe_ifvg_in_full_setup":True,
     "negative_low_not_protected_without_prior_sweep_in_example":True,
     "four_step_checklist_daily_bias_sweep_htf_fvg_reaction_ltf_ifvg":True},
    "limits":{
     "exact_moment_protection_begins_unresolved":True,
     "sweep_alone_as_sufficient_condition_unresolved":True,
     "exact_protected_endpoint_unresolved":True,
     "negative_example_is_independent_failed_long_trade":False,
     "symmetric_high_rule_established":False}
   }
  },
  "crosswalk":{
   "day26_role":"One historical bearish Protected High example plus a separate expiry statement for SMT confluence.",
   "day47_role":"Historical SMT hierarchy and abstention context; not the July checklist Protected Low source.",
   "july_checklist_role":"Separate historical bullish Protected Low example; not the Day47 SMT-hierarchy passage.",
   "distinction":"Protected swing lifecycle, SMT-confluence expiry and external-versus-internal liquidity relevance are separate concepts.",
   "no_symmetric_high_low_formula":True,"historical_2025_only":True,
   "definitive_2026_rule_confirmed":False
  },
  "six_case_queue":{
   "rows":len(rows),"unique_rule_references":sorted(refs),
   "same_generic_reference_on_all_six_rows":True,
   "row_specific_source_frame_or_audio_reference_present":False,
   "decision_fields_per_row":len(DECISION_FIELDS),
   "review_evidence_fields_per_row":len(REVIEW_FIELDS),
   "populated_manual_fields":0,"pending_rows":len(rows),
   "july_checklist_is_separate_from_queue_rule_reference":True,
   "source_rule_reference_does_not_map_each_market_event_to_a_historical_video_case":True
  },
  "section475_bridge":{
   "candidate_records":packet["candidate_bridge"]["joined_candidate_records"],
   "manual_selections":packet["manual_swing_selections"],
   "source_selector_certified":False,"candidate_sensitivity_promoted":False
  },
  "limitations":[
   "All three source caption tracks are ASR/caption evidence, not independently audio-verified transcripts.",
   "Day26 and Day47 chart stills do not prove exact cross-instrument bar alignment or selected price endpoints.",
   "Day47 screenshot panes use different timeframes and/or viewports in the reviewed passage; exact NQ/ES SMT pairing is not recoverable.",
   "The July negative example is a concurrent short context, not an independently verified losing long.",
   "The six 2026 rows share generic rule references; no row-specific original mentor chart/audio mapping has been supplied.",
   "Historical 2025 examples do not establish the definitive 2026 rule or a universal protected-swing expiry condition."
  ],
  "source_selector_certified":False,"protected_swing_lifecycle_certified":False,
  "symmetric_rule_confirmed":False,"trade_signals":0,"backtest_trades":0,"live_orders":0,
  "execution_authorized":False
 }

def main():
 r=build()
 PUBLIC.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({"section":r["section"],"day26_frames":len(r["sources"]["day26_protected_high"]["new_frames"]),
  "day47_frames":len(r["sources"]["day47_smt_hierarchy"]["frames"]),
  "july_frames":len(r["sources"]["july_2025_four_step_checklist"]["reopened_frames"]),
  "queue_rows":r["six_case_queue"]["rows"],"manual_fields":r["six_case_queue"]["populated_manual_fields"],
  "sha256":digest(PUBLIC)},ensure_ascii=False),flush=True)
if __name__=="__main__": main()
