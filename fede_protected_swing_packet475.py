"""Source-bounded Day47 visual review and six-case protected-swing evidence packet.
No swing is selected or labelled; this is a manual-review aid.
"""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import csv,io,json,re,unicodedata
from fede_ifvg_version_scope import cues,window
from fede_causal_swing_break_audit import build_audit
from fede_protected_swing_source_protocol import DECISION_FIELDS,REVIEW_FIELDS
from fede_local_journal_store import canonical,digest
from fede_local_journal_backup import write_new
ROOT=Path(__file__).resolve().parent
DOC=ROOT/"Fede/Research_Package_v14/Docs Modelo de Fede"
MANUAL=ROOT/"reports/fede_b2026_protected_swing_review_2026-12-03.csv"
PARENT=ROOT/"reports/fede_causal_swing_break_audit_2026-12-04.json"
MANIFEST=ROOT/"reports/fede_day47_topdown_visual_evidence_2026-12-05/manifest.json"
CAPTION=ROOT/"reports/_source_caption_temp/IBQs-wdBQ6g.es.vtt"
DATA=ROOT/"data/multialphas_sample/MNQ_1m_sample.csv"
PUBLIC=ROOT/"reports/fede_protected_swing_packet_section475_2026-12-13.json"
CANDIDATES=ROOT/"reports/fede_protected_swing_candidates_section475_2026-12-13.csv"
CASES=ROOT/"reports/fede_protected_swing_cases_section475_2026-12-13.csv"
PARENT_SHA="7415538bbf0ca901cd0fc321e9c367880f902f6ba69c03610929c6f08dcf43ce"
MANUAL_SHA="1daf4655a56c6144fce49398731237457fd5399f99c960ca7ae24503fad935bc"
MANIFEST_SHA="cbeb7d89cfa7f5e7309c70c38f3edad71691fe0894cf958fdde3f0872b0d4be1"
CAPTION_SHA="e829a4616883551353ffffda780f61f56008273b049f43e46c09bdef59a5f7a7"
FRAME_NOTES={
  122:"4H chart and visible top-down checklist: Daily bias, liquidity sweep on 15m/1H/4H, POI reaction, structure/continuation, opposing liquidity, IFVG, CISD retest and SMT. Historical checklist only.",
  188:"Chart context accompanying the internal-low/external-liquidity explanation. Caption distinguishes an internal low from the external liquidity low; an internal-only take without POI reaction and trend alignment was not a buy in this example.",
  221:"Chart context for the narrated sequence: high taken, POI reaction, bearish structure break and FVG invalidation. Does not define a universal swing selector.",
  561:"1H chart during the causal-swing explanation. Caption says the 1H high that caused the low was broken while the 4H trend could remain bearish.",
  1171:"Replay chart with MNQ 4H and MES 1H panes. Caption calls previous-day high a relevant 4H swing high and external-liquidity objective; panes are not same timeframe or proven synchronized.",
  1336:"Daily MNQ/MES chart context for the daily previous-low and external daily swing-low objective discussion. No exact OHLC export or aligned-pair proof."
}
CAPTION_CHECKS={
 "internal_external":(188,218,("minimo interno","minimo de liquidez externa","toma de liquidez con una reaccion","no estaba reaccionando","no era a favor de la tendencia")),
 "sequence":(221,250,("liquidar un maximo","reaccionar a un punto de interes","romper estructura de la baja")),
 "causal_1h_vs_4h":(561,572,("estructura de una hora","maximo que causo este minimo","tendencia bajista")),
 "pdh_4h_external":(1159,1190,("previous day high","swing high de 4 horas","liquidez externa")),
 "daily_external_low":(1335,1355,("cerro por debajo del minimo","swing llow","liquidez externa","temporalidad de dia")),
 "internal_break_abstention":(1550,1585,("aunque sea interno","no seria lo recomendable para operar","no tienen claridad","temporalidad altas","temporalidad medias"))
}
def h(path):return sha256(Path(path).read_bytes()).hexdigest()
def norm(s):
    s=re.sub(r"<[^>]+>"," ",str(s))
    return "".join(c for c in unicodedata.normalize("NFKD",s).lower() if not unicodedata.combining(c))
def csv_text(rows,fields):
    out=io.StringIO(newline="")
    w=csv.DictWriter(out,fieldnames=fields,extrasaction="ignore",lineterminator="\n")
    w.writeheader();w.writerows(rows)
    return out.getvalue()
def build():
    if h(PARENT)!=PARENT_SHA or h(MANUAL)!=MANUAL_SHA or h(MANIFEST)!=MANIFEST_SHA or h(CAPTION)!=CAPTION_SHA:raise ValueError("Pinned source identity changed")
    parent=json.loads(PARENT.read_text(encoding="utf-8"))
    rebuilt=build_audit()
    if rebuilt!=parent:raise ValueError("Causal candidate audit no longer reproduces")
    manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
    if manifest["source_video"]["video_id"]!="IBQs-wdBQ6g" or manifest["source_caption_track"]["sha256"]!=CAPTION_SHA:raise ValueError("Day47 source identity mismatch")
    frame_map={int(x["offset_seconds"]):x for x in manifest["frame_extraction"]["frames"]}
    frames=[]
    for offset,note in FRAME_NOTES.items():
        meta=frame_map[offset];path=ROOT/"reports/fede_day47_topdown_visual_evidence_2026-12-05"/meta["file"]
        if h(path)!=meta["sha256"]:raise ValueError("Frame identity mismatch: "+meta["file"])
        frames.append(dict(offset_seconds=offset,file=meta["file"],sha256=meta["sha256"],description=meta["description"],review_observation=note))
    cap=cues(CAPTION.read_bytes());caption_spans={}
    for key,(start,end,terms) in CAPTION_CHECKS.items():
        excerpt=norm(window(cap,start,end))
        missing=[term for term in terms if term not in excerpt]
        if missing:raise ValueError("Caption anchor missing for "+key+": "+repr(missing))
        caption_spans[key]=dict(start_seconds=start,end_seconds=end,verified_terms=list(terms))
    with MANUAL.open(encoding="utf-8-sig",newline="") as f:manual=list(csv.DictReader(f))
    if len(manual)!=6 or len({x["event_id"] for x in manual})!=6:raise ValueError("Manual queue must contain six unique events")
    if any(x["review_status"]!="pending" for x in manual):raise ValueError("Manual queue status changed")
    if any(str(x[k]).strip() for x in manual for k in DECISION_FIELDS+REVIEW_FIELDS):raise ValueError("Manual adjudication unexpectedly populated")
    ids={x["event_id"] for x in manual}
    by_id={x["event_id"]:x for x in manual}
    parent_ids={x["event_id"] for x in parent["rows"]}
    if not ids.issubset(parent_ids):raise ValueError("Manual event missing causal candidate inventory")
    selected=[x for x in parent["rows"] if x["event_id"] in ids]
    excluded=[x for x in parent["rows"] if x["event_id"] not in ids]
    if len(selected)!=127 or len(excluded)!=24:raise ValueError("Unexpected manual/adjacent event partition")
    candidates=[]
    for x in selected:
        pre=x["pre_penetration"];at=x["at_ifvg_decision"]
        m=by_id[x["event_id"]]
        parts=x["sweep_group_id"].split("|")
        if len(parts)!=4:raise ValueError("Unexpected sweep group identity")
        candidates.append(dict(event_id=x["event_id"],sweep_group_id=x["sweep_group_id"],
            trading_date=m["trading_date"],direction=m["direction"],level_name=parts[1],level_price=parts[2],
            reclaim_available_at_et=parts[3],decision_et=x["decision_et"],freeze_et=x["freeze_et"],
            timeframe_minutes=x["timeframe_minutes"],pivot_width_sensitivity=x["pivot_width_sensitivity"],
            candidate_side=x["candidate_side"],candidate_index=x["candidate_index_chronological_among_last_two"],
            pivot_et=pre["pivot_et"],candidate_available_et=pre["swing_available_et"],candidate_price=pre["swing_level"],
            pre_penetration_status=pre["wick_vs_close_observation"],
            pre_first_wick_available_at_et=(pre["first_strict_wick_breach"] or {}).get("available_at_bar_close_et"),
            pre_first_close_available_at_et=(pre["first_strict_close_beyond"] or {}).get("available_at_bar_close_et"),
            at_decision_status=at["wick_vs_close_observation"],
            first_wick_available_at_et=(at["first_strict_wick_breach"] or {}).get("available_at_bar_close_et"),
            first_close_available_at_et=(at["first_strict_close_beyond"] or {}).get("available_at_bar_close_et"),
            candidate_scope="unassigned",structure_label=None,source_swing_selected=False,eligible_for_trade_signal=False))
    fields=list(candidates[0].keys());candidate_csv=csv_text(candidates,fields).encode("utf-8")
    case_rows=[]
    for m in manual:
        group=[x for x in candidates if x["event_id"]==m["event_id"]]
        if not group:raise ValueError("Empty case candidate inventory")
        counts=Counter((x["timeframe_minutes"],x["pivot_width_sensitivity"]) for x in group)
        statuses=Counter(x["at_decision_status"] for x in group)
        case_rows.append(dict(event_id=m["event_id"],sweep_group_id=group[0]["sweep_group_id"],trading_date=m["trading_date"],
            direction=m["direction"],decision_et=m["decision_et"],source_rule_reference=m["source_rule_reference"],
            candidate_records=len(group),tf15_width1=counts[(15,1)],tf15_width2=counts[(15,2)],
            tf60_width1=counts[(60,1)],tf60_width2=counts[(60,2)],tf240_width1=counts[(240,1)],tf240_width2=counts[(240,2)],
            no_strict_wick_breach=statuses["no_strict_wick_breach"],wick_only=statuses["wick_only_by_cutoff"],
            wick_and_close_same_bar=statuses["wick_and_close_beyond_same_bar"],wick_then_close_later=statuses["wick_then_close_beyond_later_bar"],
            review_status=m["review_status"],manual_decision_fields_blank=True))
    case_fields=list(case_rows[0].keys());case_csv=csv_text(case_rows,case_fields).encode("utf-8")
    by_tf=Counter((x["timeframe_minutes"],x["pivot_width_sensitivity"]) for x in candidates)
    statuses=Counter(x["at_decision_status"] for x in candidates)
    excluded_ids=Counter(x["event_id"] for x in excluded)
    report=dict(section=475,scope="historical 2025 Day47 context plus 2026 six-case candidate review packet; no source rule promotion",
        source_visual_review=dict(video_id="IBQs-wdBQ6g",upload_date=manifest["source_video"]["upload_date"],
            manifest_sha256=MANIFEST_SHA,caption_sha256=CAPTION_SHA,caption_type=manifest["source_caption_track"]["provenance"],
            frames_reviewed=len(frames),frame_total=manifest["frame_extraction"]["frame_count"],frames=frames,
            caption_spans=caption_spans,internal_external_distinction_supported=True,
            causal_1h_break_can_coexist_with_bearish_4h_context_supported=True,
            previous_day_high_as_relevant_4h_swing_external_liquidity_supported=True,
            daily_external_swing_low_context_supported=True,
            internal_structure_break_alone_not_enough_when_htf_mtf_unclear_supported=True,
            audio_independently_verified=False,chart_prices_exactly_recovered=False,
            historical_2025_only=True,definitive_2026_promotion=False),
        candidate_bridge=dict(parent_report_sha256=PARENT_SHA,parent_rebuilt_exactly=True,
            manual_queue_sha256=MANUAL_SHA,mnq_minute_data_sha256=h(DATA),manual_cases=len(manual),
            parent_candidate_records=len(parent["rows"]),joined_candidate_records=len(candidates),
            excluded_adjacent_candidate_records=len(excluded),excluded_adjacent_events=dict(excluded_ids),
            candidate_records_by_tf_width={f"{tf}m_width{width}":by_tf[(tf,width)] for tf in (15,60,240) for width in (1,2)},
            wick_close_status_counts=dict(statuses),cases=case_rows,
            candidate_csv_sha256=sha256(candidate_csv).hexdigest(),case_csv_sha256=sha256(case_csv).hexdigest(),
            candidate_scope_assigned=False,source_swing_selected=False,protected_high_low_adjudicated=False,
            pivot_widths_are_sensitivity_only=True,inventory_is_mnq_1m_derived=True),
        manual_requirements=dict(decision_fields=list(DECISION_FIELDS),review_evidence_fields=list(REVIEW_FIELDS),
            pending_rows=6,fields_populated=0,original_manual_queue_unchanged=True),
        interpretation_limits=[
            "Day47 is historical 2025 context, not definitive 2026 source authority.",
            "The Spanish captions are automatic and were hash-checked, not independently audio-verified.",
            "Sampled frames show chart context, not exported editable chart data or exact prices.",
            "A 1H causal swing break can coexist with a bearish 4H trend; do not promote an internal break to a higher-timeframe trend change automatically.",
            "The 127 MNQ candidate records are sensitivity inventory, not 127 unique swings, independent trades or source selections.",
            "The 24 excluded records belong to an adjacent Sep25 15m IFVG event, not the six exact manual queue event IDs.",
            "15m/60m/240m widths 1/2 are candidate sensitivities only; 240m width2 coverage is sparse and absence is not proof of no swing.",
            "No Day47 rule, 2025 protected-low example or Day26 protected-high example is transferred to definitive 2026 without separate source adjudication."
        ],
        manual_swing_selections=0,structure_labels=0,source_selector_certified=False,
        source_model_certified=False,holdout_certified=False,trade_signals=0,backtest_trades=0,live_orders=0,execution_authorized=False)
    return report,candidate_csv,case_csv
def main():
    r,cases,cases2=build()
    write_new(PUBLIC,canonical(r).encode("utf-8"))
    write_new(CANDIDATES,cases)
    write_new(CASES,cases2)
    print("SUMMARY",r["candidate_bridge"]["manual_cases"],r["candidate_bridge"]["joined_candidate_records"],
        r["candidate_bridge"]["candidate_records_by_tf_width"],r["candidate_bridge"]["wick_close_status_counts"],
        "SHA",digest(r),flush=True)
if __name__=="__main__":main()
