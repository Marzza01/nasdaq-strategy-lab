"""Causal HTF swing, structure-range and FVG-POI evidence packet for manual Fede review.

This module inventories confirmed candidates only. It never chooses external structure,
protected swings, Daily Bias, POI validity, model, target or trade eligibility.
"""
from __future__ import annotations
from pathlib import Path
import json
import math
import pandas as pd
from fede_b2026_visual_review import load_source_frames,_daily_weekly_bars_as_of
from fede_full_session_data import load_symbol
from fede_structure_range_review import range_review

ROOT=Path(__file__).resolve().parent
REPORTS=ROOT/"reports"
SWINGS=REPORTS/"fede_htf_swing_review_2026-12-03.json"
RANGES=REPORTS/"fede_structure_range_review_2026-12-03.json"
EXECUTION=REPORTS/"fede_b2026_priority_execution_path_audit_2026-11-30.csv"
CHRONOLOGY=REPORTS/"fede_b2026_priority_chronology_audit_2026-11-30.csv"
DAILY=REPORTS/"fede_daily_bias_priority_review_2026-12-03.json"
COVERAGE=REPORTS/"fede_b2026_htf_context_coverage_2026-12-03.json"
POI=REPORTS/"fede_b2026_poi_contact_evidence_2026-12-03.csv"
OCT07_EARLY=REPORTS/"fede_oct07_early_poi_target_review_2026-12-03.json"
SOURCE_INDEX=REPORTS/"methodology_source_visual_index_2026-12-03.json"
QUESTIONS=REPORTS/"methodology_source_review_questions_2026-12-03.json"
OUT_PIVOTS=REPORTS/"fede_b2026_structure_pivot_candidates_2026-12-03.csv"
OUT_RANGES=REPORTS/"fede_b2026_structure_range_candidates_2026-12-03.csv"
OUT_POI=REPORTS/"fede_b2026_fvg_poi_candidates_2026-12-03.csv"
OUT_EVENTS=REPORTS/"fede_b2026_structure_poi_case_summary_2026-12-03.csv"
OUT_JSON=REPORTS/"fede_b2026_structure_poi_adjudication_2026-12-03.json"
OUT_PROTECTED=REPORTS/"fede_b2026_protected_swing_review_2026-12-03.csv"
OUT_MD=ROOT/"FEDE_B2026_STRUCTURE_POI_ADJUDICATION_2026-12-03.md"
TIMEFRAMES=(("1w",10080),("1d",1440),("4h",240),("1h",60),("15m",15))
PIVOT_WIDTHS=(1,2)
PROTECTED_SWING_SOURCE_CHECKLIST=(
    "Confirm the higher-timeframe direction before evaluating the candidate swing.",
    "Select a relevant external liquidity swing, not an arbitrary internal pivot.",
    "Check whether correlated NQ/ES instruments show SMT at that external swing.",
    "Confirm that the SMT is aligned with the higher-timeframe direction; do not force countertrend SMT.",
    "Inspect whether structure breaks in the intended direction and price reacts to a POI/FVG.",
    "Record the protected high/low level and whether the stop reference belongs beyond it.",
    "Record the intended liquidity objective and expire the SMT/protected reference once that objective is reached.",
    "Do not import the failed-BOS/protected-high rule attributed to another mentor; Day 26 says the presenter does not use it.",
)

PROTECTED_REVIEW_FIELDS=(
    "htf_direction_evidence",
    "external_liquidity_swing",
    "nq_es_smt_at_external_swing",
    "smt_aligned_with_htf_direction",
    "structure_break_and_poi_fvg_reaction",
    "protected_high_low_and_stop_reference",
    "liquidity_objective_and_smt_expiry",
    "exclude_other_mentor_failed_bos_rule",
)


def build_protected_swing_review(events):
    """Create an event-specific manual worksheet; never infer reviewer decisions."""
    columns=["event_id","sweep_group_id","trading_date","direction","decision_et"]
    review=events[columns].copy()
    for field in PROTECTED_REVIEW_FIELDS:
        review[field]=""
    review["source_frame_reference"]=""
    review["source_audio_timestamp"]=""
    review["reviewer_rationale"]=""
    review["source_rule_reference"]="Day 26 15:31-18:04; Day 47 20:19-21:45"
    review["review_status"]="pending"
    return review


def _present(value):
    return value is not None and pd.notna(value) and str(value).strip() not in ("","nan","None")

def _truth(value):
    return bool(value) if _present(value) else False

def _location(price,low,high):
    price,low,high=map(float,(price,low,high))
    if price<low:return "below"
    if price>high:return "above"
    return "inside_or_at"

def _fvg_poi_screen(row,decision):
    """Conservative evidence screen; not a source-defined POI validity rule."""
    contact=row.get("first_contact_available_et")
    exit_at=row.get("first_later_directional_exit_close_et")
    opposite=row.get("first_later_opposite_far_edge_close_et")
    if not (_truth(row.get("direction_aligned")) and
            _truth(row.get("formed_before_penetration_bar")) and
            not _truth(row.get("prior_far_edge_reached")) and
            not _truth(row.get("prior_tf_body_close_beyond")) and
            _present(contact) and _present(exit_at) and not _present(opposite)):
        return False
    return pd.Timestamp(contact)<=pd.Timestamp(exit_at)<=decision


def _confirmed_context_pivots(bars,left,right):
    """Strict unique pivots on completed daily/weekly context bars."""
    if left<1 or right<1:raise ValueError("positive pivot widths required")
    sides={"low":[],"high":[]}
    for index in range(left,len(bars)-right):
        previous=bars[index-left:index]
        following=bars[index+1:index+right+1]
        current=bars[index]
        confirm=bars[index+right]
        pivot_at=pd.Timestamp(current["timestamp"])
        available=pd.Timestamp(confirm["bucket_end"])
        if pivot_at.tzinfo is None or available.tzinfo is None or pivot_at>=available:
            raise ValueError("daily/weekly pivot timestamps must be aware and ordered")
        for side,key in (("low","low"),("high","high")):
            value=float(current[key])
            values=[float(x[key]) for x in previous+following]
            unique=(all(value<x for x in values) if side=="low" else all(value>x for x in values))
            if unique:
                sides[side].append(dict(price=value,pivot_et=pivot_at.isoformat(),
                    available_et=available.isoformat()))
    return {side:items[-2:] for side,items in sides.items()}

def _pivot_row(event,meta,record,snapshot,side,ordinal,pivot,cutoff,weekly):
    available=pd.Timestamp(pivot["available_et"])
    pivot_at=pd.Timestamp(pivot["pivot_et"])
    if available>cutoff or pivot_at>=available:
        raise ValueError("pivot is not causally confirmed at snapshot")
    if not math.isfinite(float(pivot["price"])) or float(pivot["price"])<=0:
        raise ValueError("invalid pivot price")
    close=float(meta["entry_ifvg_inversion_close"])
    direction=str(meta["direction"])
    opposing=(side=="high" and direction=="short") or (side=="low" and direction=="long")
    return dict(event_id=event["event_id"],sweep_group_id=event["sweep_group_id"],
        trading_date=event["trading_date"],variant="primary" if meta["is_primary_review_variant"] else "alternative",
        is_primary_variant=bool(meta["is_primary_review_variant"]),direction=direction,
        ifvg_timeframe_minutes=int(meta["ifvg_timeframe_minutes"]),
        timeframe_minutes=int(record["timeframe_minutes"]),
        timeframe_label=record.get("timeframe_label",{15:"15m",60:"1h",240:"4h"}.get(int(record["timeframe_minutes"]),str(record["timeframe_minutes"]))),
        context_bar_count=int(record.get("context_bar_count",0)),
        pivot_width=int(record["pivot_width"]),snapshot=snapshot,snapshot_cutoff_et=cutoff.isoformat(),side=side,
        ordinal_from_oldest=int(ordinal),price=float(pivot["price"]),pivot_et=pivot_at.isoformat(),
        available_et=available.isoformat(),
        age_minutes_at_snapshot=(cutoff-available).total_seconds()/60,
        opposing_side_pivot_candidate=bool(opposing),
        relation_to_ifvg_close=_location(close,float(pivot["price"]),float(pivot["price"])),
        distance_from_ifvg_close_points=abs(close-float(pivot["price"])),
        weekly_bar_count=int(weekly["weekly_bar_count"]),
        weekly_context_status=weekly["weekly_context_status"],
        selected_external_swing="",selected_protected_swing="",manual_structure_label="",
        reviewer_rationale="",review_status="pending")

def _range_row(row,meta,weekly):
    low=row["low"];high=row["high"]
    freeze=pd.Timestamp(row["freeze_et"])
    decision=pd.Timestamp(row["decision_et"])
    la=pd.Timestamp(low["available_et"]);ha=pd.Timestamp(high["available_et"])
    lp=pd.Timestamp(low["pivot_et"]);hp=pd.Timestamp(high["pivot_et"])
    lo=float(low["price"]);hi=float(high["price"])
    if not (0<lo<hi and lp<la<=freeze and hp<ha<=freeze and freeze<=decision):
        raise ValueError("invalid or unconfirmed candidate range")
    close=float(meta["entry_ifvg_inversion_close"])
    event_id=row["event_id"]
    candidate_id=f"{event_id}|{row['timeframe_minutes']}m|w{row['pivot_width']}|L{lo:.2f}@{lp.isoformat()}|H{hi:.2f}@{hp.isoformat()}"
    pre=row["pre"];post=row["post"]
    return dict(candidate_range_id=candidate_id,event_id=event_id,
        sweep_group_id=meta["sweep_group_id"],trading_date=meta["trading_date"],
        variant="primary" if meta["is_primary_review_variant"] else "alternative",
        is_primary_variant=bool(meta["is_primary_review_variant"]),direction=meta["direction"],
        ifvg_timeframe_minutes=int(meta["ifvg_timeframe_minutes"]),
        timeframe_minutes=int(row["timeframe_minutes"]),
        timeframe_label=row.get("timeframe_label",{15:"15m",60:"1h",240:"4h"}.get(int(row["timeframe_minutes"]),str(row["timeframe_minutes"]))),
        pivot_width=int(row["pivot_width"]),low_price=lo,low_pivot_et=lp.isoformat(),low_available_et=la.isoformat(),
        high_price=hi,high_pivot_et=hp.isoformat(),high_available_et=ha.isoformat(),
        range_height_points=hi-lo,anchor_available_et=row["anchor_available_et"],
        freeze_et=row["freeze_et"],decision_et=row["decision_et"],
        decision_close=close,decision_close_location=_location(close,lo,hi),
        pre_observed_minutes=int(pre["observed_minutes"]),
        pre_first_high_excursion_available_et=pre["first_high_excursion_available"],
        pre_first_low_excursion_available_et=pre["first_low_excursion_available"],
        pre_first_close_above_available_et=pre["first_close_above_available"],
        pre_first_close_below_available_et=pre["first_close_below_available"],
        pre_last_close=pre["last_close"],pre_last_close_location=pre["last_close_location"],
        post_observed_minutes=int(post["observed_minutes"]),
        post_first_high_excursion_available_et=post["first_high_excursion_available"],
        post_first_low_excursion_available_et=post["first_low_excursion_available"],
        post_first_close_above_available_et=post["first_close_above_available"],
        post_first_close_below_available_et=post["first_close_below_available"],
        post_last_close=post["last_close"],post_last_close_location=post["last_close_location"],
        weekly_bar_count=int(weekly["weekly_bar_count"]),
        weekly_context_status=weekly["weekly_context_status"],
        selected_external_range="",selected_protected_swing="",manual_structure_label="",
        reviewer_rationale="",reviewer_confidence="",review_status="pending")

def build_packet():
    swing_rows=json.loads(SWINGS.read_text(encoding="utf-8"))
    range_doc=json.loads(RANGES.read_text(encoding="utf-8"))
    execution=pd.read_csv(EXECUTION)
    chronology=pd.read_csv(CHRONOLOGY)
    daily=json.loads(DAILY.read_text(encoding="utf-8"))
    coverage=json.loads(COVERAGE.read_text(encoding="utf-8"))
    poi=pd.read_csv(POI)
    early=json.loads(OCT07_EARLY.read_text(encoding="utf-8"))
    source_index=json.loads(SOURCE_INDEX.read_text(encoding="utf-8"))
    questions=json.loads(QUESTIONS.read_text(encoding="utf-8"))
    _,_,_,daily_frame=load_source_frames()
    minute,_=load_symbol("MNQ")
    minute=minute.set_index("timestamp_local").sort_index()

    if execution.event_id.duplicated().any() or chronology.event_id.duplicated().any():
        raise ValueError("ambiguous event identity")
    if len(execution)!=7 or len(swing_rows)!=42 or len(range_doc["rows"])==0:
        raise ValueError("unexpected source cohort")
    if len(daily)!=6 or len({x["sweep_group_id"] for x in daily})!=6:
        raise ValueError("unexpected Daily Bias review cohort")
    exec_map={r.event_id:r._asdict() for r in execution.itertuples(index=False)}
    chron_map={r["event_id"]:r for r in chronology.to_dict("records")}
    daily_map={r["event_id"]:r for r in daily}
    coverage_map={r["event_id"]:r for r in coverage["rows"]}
    coverage_group_map={exec_map[r["event_id"]]["sweep_group_id"]:r for r in coverage["rows"] if r["event_id"] in exec_map}
    primary_ids=set(execution.loc[execution.is_primary_review_variant,"event_id"])
    if set(daily_map)!=primary_ids:
        raise ValueError("primary event set differs from Daily Bias packet")

    pivot_output=[]
    context_range_rows=[]
    context_done=set()
    for record in swing_rows:
        event_id=record["event_id"]
        if event_id not in exec_map or event_id not in chron_map:
            raise ValueError("swing record references unknown event")
        meta=exec_map[event_id];event=chron_map[event_id];weekly=coverage_group_map[meta["sweep_group_id"]]
        if record["sweep_group_id"]!=meta["sweep_group_id"]:
            raise ValueError("sweep group mismatch")
        for snapshot,key,cutoff_key in (
            ("pre_penetration","pre_penetration","pre_penetration_cutoff"),
            ("at_decision","at_decision","decision_cutoff")):
            cutoff=pd.Timestamp(record[cutoff_key])
            for side in ("low","high"):
                for i,pivot in enumerate(record[key][side],start=1):
                    pivot_output.append(_pivot_row(event,meta,record,snapshot,side,i,pivot,cutoff,weekly))
            context_key=(event_id,snapshot)
            if context_key not in context_done:
                context_done.add(context_key)
                context_event=pd.Series(dict(event_id=event_id,trading_date=event["trading_date"],
                    ifvg_available_at=cutoff.isoformat()))
                context=_daily_weekly_bars_as_of(context_event,daily_frame,daily_count=12,weekly_count=6)
                for label,tf_minutes,bars in (("1d",1440,context["daily"]),("1w",10080,context["weekly"])):
                    for width in PIVOT_WIDTHS:
                        candidates=_confirmed_context_pivots(bars,width,width)
                        context_record=dict(timeframe_minutes=tf_minutes,timeframe_label=label,
                            pivot_width=width,context_bar_count=len(bars))
                        for side in ("low","high"):
                            for i,pivot in enumerate(candidates[side],start=1):
                                pivot_output.append(_pivot_row(event,meta,context_record,snapshot,side,i,pivot,cutoff,weekly))
                        if snapshot=="pre_penetration":
                            freeze=pd.Timestamp(record["pre_penetration_cutoff"])
                            decision=pd.Timestamp(record["decision_cutoff"])
                            for low in candidates["low"]:
                                for high in candidates["high"]:
                                    if float(low["price"])>=float(high["price"]):continue
                                    rr=range_review(minute,low,high,freeze,decision)
                                    rr.update(event_id=event_id,timeframe_minutes=tf_minutes,
                                        timeframe_label=label,pivot_width=width)
                                    context_range_rows.append(rr)

    range_output=[]
    for row in range_doc["rows"]+context_range_rows:
        event_id=row["event_id"]
        if event_id not in exec_map:raise ValueError("range record references unknown event")
        range_output.append(_range_row(row,exec_map[event_id],coverage_group_map[exec_map[event_id]["sweep_group_id"]]))

    poi_output=[]
    for r in poi.to_dict("records"):
        event_id=str(r["event_id"])
        if event_id not in exec_map:raise ValueError("POI row references unknown event")
        meta=exec_map[event_id]
        decision=pd.Timestamp(meta["ifvg_available_at_et"])
        candidate=_fvg_poi_screen(r,decision)
        poi_output.append(dict(event_id=event_id,sweep_group_id=r["sweep_group_id"],
            trading_date=r["trading_date"],variant="primary" if meta["is_primary_review_variant"] else "alternative",
            is_primary_variant=bool(meta["is_primary_review_variant"]),
            decision_et=decision.isoformat(),direction=meta["direction"],poi_tf=int(r["poi_tf"]),
            formed_et=r["formed_et"],lower=float(r["lower"]),upper=float(r["upper"]),
            formed_before_penetration_bar=_truth(r["formed_before_penetration_bar"]),
            direction_aligned=_truth(r["direction_aligned"]),prior_touch_minutes=int(r["prior_touch_minutes"]),
            prior_far_edge_reached=_truth(r["prior_far_edge_reached"]),
            prior_tf_body_close_beyond=_truth(r["prior_tf_body_close_beyond"]),
            first_contact_available_et=r["first_contact_available_et"],
            contact_phase=r["contact_phase"],
            first_later_directional_exit_close_et=r["first_later_directional_exit_close_et"],
            first_later_opposite_far_edge_close_et=r["first_later_opposite_far_edge_close_et"],
            conservative_fvg_poi_evidence_candidate=bool(candidate),
            manual_poi_adjudication="",reviewer_rationale="",review_status="pending"))

    pivots=pd.DataFrame(pivot_output)
    ranges=pd.DataFrame(range_output)
    pois=pd.DataFrame(poi_output)
    primary=execution.loc[execution.is_primary_review_variant].copy()
    events_out=[]
    for e in primary.to_dict("records"):
        event_id=e["event_id"];d=chron_map[event_id];w=coverage_map[event_id]
        ep=pivots.loc[(pivots.event_id==event_id)&(pivots.snapshot=="pre_penetration")]
        ed=pivots.loc[(pivots.event_id==event_id)&(pivots.snapshot=="at_decision")]
        er=ranges.loc[ranges.event_id==event_id]
        eq=pois.loc[(pois.event_id==event_id)&pois.conservative_fvg_poi_evidence_candidate]
        ptotal=pois.loc[pois.event_id==event_id]
        manual=daily_map[event_id]["manual_annotations"]
        if any(_present(v) for v in manual.values()):
            raise ValueError("manual Daily Bias fields unexpectedly populated")
        events_out.append(dict(event_id=event_id,sweep_group_id=e["sweep_group_id"],
            trading_date=e["trading_date"],strategy_window=e["strategy_window"],direction=e["direction"],
            ifvg_timeframe_minutes=int(e["ifvg_timeframe_minutes"]),decision_et=e["ifvg_available_at_et"],
            sweep_level=d["level_name"],sweep_price=float(d["level_price"]),
            penetration_available_at_et=d["penetration_available_at_et"],
            reclaim_available_at_et=d["reclaim_available_at_et"],
            penetration_to_reclaim_minutes=float(d["penetration_to_reclaim_minutes"]),
            reclaim_to_ifvg_minutes=float(d["reclaim_to_ifvg_minutes"]),
            same_bar_penetration_reclaim=_truth(d["same_bar_penetration_reclaim"]),
            same_window_sequence=_truth(d["same_window_sequence"]),
            weekly_bar_count=int(w["weekly_bar_count"]),weekly_context_status=w["weekly_context_status"],
            multiweek_swing_sequence_visible=_truth(w["multiweek_swing_sequence_visible"]),
            pre_penetration_pivot_candidates=len(ep),decision_pivot_candidates=len(ed),
            candidate_structure_range_pairs=len(er),
            fvg_poi_evidence_rows=len(ptotal),
            conservative_fvg_poi_evidence_candidates=len(eq),
            manual_daily_bias="",manual_external_range="",manual_protected_swing="",
            manual_poi="",manual_model="",review_status="pending_original_source_and_visual_adjudication"))

    events_df=pd.DataFrame(events_out)
    primary_pivots=pivots.loc[pivots.is_primary_variant]
    primary_ranges=ranges.loc[ranges.is_primary_variant]
    primary_pois=pois.loc[pois.is_primary_variant]
    candidate_pois=primary_pois.loc[primary_pois.conservative_fvg_poi_evidence_candidate]
    range_by_event_timeframe={}
    for (day,tf),group in primary_ranges.groupby(["trading_date","timeframe_label"]):
        range_by_event_timeframe.setdefault(str(day),{})[str(tf)]=int(len(group))
    for day in events_df.trading_date.astype(str):
        range_by_event_timeframe.setdefault(day,{})
        for label,_ in TIMEFRAMES:range_by_event_timeframe[day].setdefault(label,0)
    daily_weekly_pivots=primary_pivots.loc[primary_pivots.timeframe_label.isin(["1d","1w"])]
    daily_weekly_ranges=primary_ranges.loc[primary_ranges.timeframe_label.isin(["1d","1w"])]
    fede_questions=[x for x in questions["cases"] if x.get("task") in ("F01","F01/F02","F02")]
    fede_sheets=[x for x in source_index["sheets"] if x.get("task") in ("F01","F01/F02","F02")]
    summary=dict(status="causal_structure_and_fvg_poi_candidate_inventory_only",
        variants=int(len(execution)),unique_sweep_groups=int(execution.sweep_group_id.nunique()),
        primary_unique_events=int(execution.loc[execution.is_primary_review_variant,"sweep_group_id"].nunique()),
        alternative_same_sweep_variants=int((~execution.is_primary_review_variant).sum()),
        pivot_candidate_rows=int(len(pivots)),primary_pivot_candidate_rows=int(len(primary_pivots)),
        daily_weekly_pivot_candidate_rows=int(len(daily_weekly_pivots)),
        pivot_candidates_by_timeframe={str(k):int(v) for k,v in primary_pivots.groupby("timeframe_label").size().items()},
        range_candidate_pairs=int(len(ranges)),primary_range_candidate_pairs=int(len(primary_ranges)),
        daily_weekly_range_candidate_pairs=int(len(daily_weekly_ranges)),
        range_candidates_by_timeframe={str(k):int(v) for k,v in primary_ranges.groupby("timeframe_label").size().items()},
        range_candidates_by_event_timeframe=range_by_event_timeframe,
        fvg_poi_evidence_rows=int(len(pois)),primary_fvg_poi_evidence_rows=int(len(primary_pois)),
        conservative_fvg_poi_evidence_candidates=int(len(candidate_pois)),
        conservative_fvg_poi_candidates_by_event={str(k):int(v) for k,v in candidate_pois.groupby("trading_date").size().items()},
        primary_events_without_conservative_fvg_poi_candidate=events_df.loc[
            events_df.conservative_fvg_poi_evidence_candidates.eq(0),"trading_date"].tolist(),
        weekly_sequence_limited_events=events_df.loc[
            ~events_df.multiweek_swing_sequence_visible,"trading_date"].tolist(),
        all_pivots_causally_confirmed=True,all_range_bounds_causally_confirmed_before_freeze=True,
        no_future_bars_added=True,manual_daily_bias_labels=0,manual_external_range_selections=0,
        manual_protected_swing_selections=0,manual_poi_adjudications=0,manual_model_selections=0,
        trade_signals=0,backtest_trades=0,live_orders=0,
        source_preview_scope=source_index["scope"],
        source_review_questions=int(len(fede_questions)),
        source_review_questions_still_pending=int(sum(x.get("review_status") not in ("complete","closed","verified") for x in fede_questions)),
        source_review_questions_partially_answered=int(sum(x.get("review_status")=="partial" for x in fede_questions)),
        protected_swing_source_references=[
            {"video_id":"l568b_-taTY","timestamps":["00:15:31","00:16:24","00:17:18","00:17:42"]},
            {"video_id":"IBQs-wdBQ6g","timestamps":["00:20:19","00:21:19"]},
        ],
        protected_swing_review_checklist_items=len(PROTECTED_SWING_SOURCE_CHECKLIST),
        protected_swing_review_worksheet_rows=int(len(events_df)),
        protected_swing_review_worksheet_fields=len(PROTECTED_REVIEW_FIELDS),
        protected_swing_review_worksheet_populated_fields=0,
        protected_swing_review_worksheet_path=str(OUT_PROTECTED.relative_to(ROOT)),
        source_preview_sheets=int(len(fede_sheets)),
        october7_earlier_candidate_available_times=sorted({str(x["variant"]["available_et"]) for x in early}),
        limitations=[
            "Pivot widths 1 and 2 are candidate-generation sensitivities, not Fede-defined external/internal swing rules.",
            "Candidate range pairs are not selected dealing ranges. No external range, BOS/MSS, protected swing or structure label is inferred.",
            "The conservative FVG POI screen is an engineering evidence filter, not a source-defined POI-validity rule. Order blocks, breakers and other POIs are not covered by this FVG-only screen.",
            "A prior far-edge touch and an opposite timeframe body close are separate evidence fields. Neither is silently converted into a universal source invalidation rule.",
            "The June 3 sample contains only one prior completed weekly candle; a multiweek swing sequence cannot be adjudicated from the available continuous sample.",
            "September 25 retains one sweep group with 5m and 15m priority variants; the earlier 1m candidate at 09:31 ET must be reviewed before either later alternative.",
            "October 7 has earlier 1m/2m/3m POI/IFVG candidates available from 09:38 ET; absence of an earlier qualifying model is not verified.",
            "August 7 penetration is recorded at 08:31 ET and reclaim at 09:58 ET, crossing the Asia/NY AM boundary; source treatment of cross-window sequence remains unverified.",
            "July 31 prior-day-high target was already reached at 18:03 ET before the candidate IFVG; target selection remains manual.",
            "Day 22/Day 32/Day 26/Day 47 storyboard previews are 320x180; timestamped auto-captions are available, but original audio and exact chart labels remain unverified.",
            "Day 26 provides an example of a protected high with HTF direction, lower-TF SMT, structure break and FVG reaction; it does not define an automatic swing selector."
        ])
    return pivots,ranges,pois,events_df,summary

def write_report():
    pivots,ranges,pois,events,summary=build_packet()
    candidate_pois=pois.loc[pois.is_primary_variant & pois.conservative_fvg_poi_evidence_candidate]
    pivots.to_csv(OUT_PIVOTS,index=False,lineterminator="\n")
    ranges.to_csv(OUT_RANGES,index=False,lineterminator="\n")
    pois.to_csv(OUT_POI,index=False,lineterminator="\n")
    events.to_csv(OUT_EVENTS,index=False,lineterminator="\n")
    protected_review=build_protected_swing_review(events)
    protected_review.to_csv(OUT_PROTECTED,index=False,lineterminator="\n")
    OUT_JSON.write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
    lines=["# Fede B-2026 - adjudicacion de estructura HTF y POI","",
        "Fecha: 2026-12-03","",
        "## Resultado de ingenieria (no adjudicacion de trading)","",
        f"- Eventos principales unicos: {summary['primary_unique_events']}",
        f"- Variantes temporales: {summary['variants']} ({summary['alternative_same_sweep_variants']} alternativa del mismo barrido)",
        f"- Pivotes confirmados inventariados: {summary['primary_pivot_candidate_rows']} en eventos principales",
        f"- De ellos, pivotes diarios/semanales: {summary['daily_weekly_pivot_candidate_rows']}",
        f"- Pares candidatos de rango: {summary['primary_range_candidate_pairs']} en eventos principales",
        f"- De ellos, pares diarios/semanales: {summary['daily_weekly_range_candidate_pairs']}",
        f"- Candidatos FVG-POI bajo el filtro conservador de evidencia: {summary['conservative_fvg_poi_evidence_candidates']}",
        f"- Preguntas originales de Fede aun pendientes: {summary['source_review_questions_still_pending']} ({summary['source_review_questions_partially_answered']} parcialmente respondidas por captions)",
        f"- Storyboard previews indexados: {summary['source_preview_sheets']} (320x180; audio original no verificado)",
        f"- Casos con secuencia semanal insuficiente: {', '.join(summary['weekly_sequence_limited_events'])}",
        "- Selecciones manuales de Daily Bias, rango externo, swing protegido, POI y modelo: 0",
        "","Los anchos de pivote 1/2 y los pares de rango son sensibilidades para inspeccion. No son reglas de seleccion de swing de Fede. El filtro POI solo examina FVG; no decide la validez de OB, breaker u otras zonas.",
        "","## Resumen por caso","",
        "| Fecha | Direccion | Ventana | Penetracion -> reclaim | Reclaim -> IFVG | Semanas previas | Pares rango | Candidatos FVG-POI |",
        "|---|---|---|---:|---:|---:|---:|---:|"]
    for r in events.itertuples():
        lines.append(f"| {r.trading_date} | {r.direction} | {r.strategy_window} | {r.penetration_to_reclaim_minutes:.0f} min | {r.reclaim_to_ifvg_minutes:.0f} min | {r.weekly_bar_count} | {r.candidate_structure_range_pairs} | {r.conservative_fvg_poi_evidence_candidates} |")
    lines += ["","## Pares de rango candidatos por caso y temporalidad","",
        "Conteo de pares generados a partir de pivotes confirmados antes de la penetracion. No implica que un par sea el rango externo relevante.",
        "","| Fecha | 1w | 1d | 4h | 1h | 15m |",
        "|---|---:|---:|---:|---:|---:|"]
    for r in events.itertuples():
        counts=summary["range_candidates_by_event_timeframe"][str(r.trading_date)]
        lines.append(f"| {r.trading_date} | {counts['1w']} | {counts['1d']} | {counts['4h']} | {counts['1h']} | {counts['15m']} |")
    lines += ["","## Pivotes candidatos mas recientes","",
        "Cada fila muestra el ultimo pivote confirmado de cada lado antes de la penetracion y al momento del IFVG. La confirmacion es causal; la relevancia estructural sigue sin seleccionar.",
        "","| Fecha | TF | Width | Pre: low | Pre: high | IFVG: low | IFVG: high |",
        "|---|---:|---:|---|---|---|---|"]
    for r in events.itertuples():
        event_id=r.event_id
        for tf_label,tf_minutes in TIMEFRAMES:
            for width in PIVOT_WIDTHS:
                def latest(snapshot,side):
                    q=pivots.loc[(pivots.event_id==event_id)&(pivots.snapshot==snapshot)&
                        (pivots.timeframe_label==tf_label)&(pivots.pivot_width==width)&(pivots.side==side)]
                    if q.empty:return "?"
                    z=q.iloc[-1]
                    return f"{z.price:.2f} @ {pd.Timestamp(z.pivot_et).strftime('%m-%d %H:%M')}"
                lines.append(f"| {r.trading_date} | {tf_label} | {width} | {latest('pre_penetration','low')} | {latest('pre_penetration','high')} | {latest('at_decision','low')} | {latest('at_decision','high')} |")
    lines += ["","## Protected High/Low - checklist de adjudicacion manual","",
        "Day 26 (15:31-18:04) muestra un ejemplo con direccion HTF, SMT en temporalidad baja, quiebre estructural y reaccion a FVG; el nivel alto queda protegido y la referencia SMT expira al alcanzar el objetivo. Day 47 (20:19-21:45) refuerza que SMT en liquidez externa es mas relevante que una divergencia arbitraria en un swing interno.",
        "Esta lista organiza la revision; no es una regla automatica ni una adjudicacion de los seis eventos:",""]
    for item in PROTECTED_SWING_SOURCE_CHECKLIST:
        lines.append("- [ ] "+item)
    lines += ["","Worksheet por evento: `reports/fede_b2026_protected_swing_review_2026-12-03.csv` (seis filas; los ocho campos de checklist, las referencias de grafico/audio y la justificacion permanecen vacios; estado pending).", "Los campos selected_protected_swing y manual_protected_swing permanecen vacios en todos los candidatos y eventos. La seleccion requiere revisar el grafico original; no se infiere del ancho de pivote.",""]
    lines += ["","## Candidatos FVG-POI conservadores","",
        "Filtro descriptivo usado: zona alineada con la direccion candidata, creada antes de la vela de penetracion, sin toque de far edge ni cierre de cuerpo mas alla antes del primer contacto, con contacto y salida direccional observables antes del IFVG, y sin cierre posterior a traves del far edge hasta la decision. No es una regla confirmada por Fede.",
        "","| Fecha | TF POI | Zona | Formacion ET | Primer contacto ET | Salida direccional ET | Contacto | Toques previos (min) |",
        "|---|---:|---:|---|---|---|---|---:|"]
    for z in candidate_pois.sort_values(["trading_date","poi_tf"]).itertuples():
        lines.append(f"| {z.trading_date} | {z.poi_tf}m | {z.lower:.2f}-{z.upper:.2f} | {z.formed_et} | {z.first_contact_available_et} | {z.first_later_directional_exit_close_et} | {z.contact_phase} | {z.prior_touch_minutes} |")
    lines += ["","## Alertas de secuencia y contexto","",
        "- **2026-06-03:** solo hay una vela semanal anterior completa (W22, cuatro sesiones). No existe secuencia multi-semanal para seleccionar swings; no se rellena con la muestra aislada de abril.",
        "- **2026-07-31:** el objetivo PDH 28410 ya habia sido alcanzado antes del IFVG. El inventario FVG muestra una zona candidata 5m 28108-28109, formada el 30-jul 13:00 y contactada el 31-jul 10:11; no equivale a adjudicacion de POI.",
        "- **2026-08-07:** la penetracion 08:31 precede la apertura NY AM; el reclaim llega 09:58 (87 min despues). La validez de una secuencia que cruza ventanas sigue pendiente.",
        "- **2026-09-25:** barrido 01:32, reclaim 09:30 e IFVG 5m/15m a 10:05/10:15. Existe un candidato IFVG 1m anterior a las 09:31; debe revisarse primero. Las variantes posteriores son un solo barrido, no dos oportunidades.",
        "- **2026-10-07:** existe una oportunidad candidata anterior con disponibilidad 09:38 (variantes 1m/2m/3m). No se ha probado que los modelos prioritarios anteriores estuvieran ausentes antes del IFVG 10:28.",
        "- **2026-10-14:** el inventario FVG conservador no encuentra candidato alineado; no se han evaluado OB, breaker ni otros POI, por lo que no es una conclusion de ausencia de POI.",
        "","## Fuentes y limitaciones","",
        "- Day 22 Daily Bias: https://www.youtube.com/watch?v=pF3-VLd0Tgg",
        "- Day 32 Estructura Interna y Externa: https://www.youtube.com/watch?v=f6s15gIdifA",
        "- Los storyboards indexados para estas lecciones son previews de 320x180; el audio completo y los niveles exactos no estan verificados.",
        "- Ningun candidato se marca como estructura externa, swing protegido, Daily Bias, POI valido, modelo 1/2/3, senal o trade.",
        "","## Archivos reproducibles","",
        "- fede_b2026_structure_poi_adjudication_packet.py",
        "- test_fede_b2026_structure_poi_adjudication_packet.py",
        "- reports/fede_b2026_structure_pivot_candidates_2026-12-03.csv",
        "- reports/fede_b2026_structure_range_candidates_2026-12-03.csv",
        "- reports/fede_b2026_fvg_poi_candidates_2026-12-03.csv",
        "- reports/fede_b2026_structure_poi_case_summary_2026-12-03.csv",
        "- reports/fede_b2026_structure_poi_adjudication_2026-12-03.json",
        "- reports/fede_b2026_protected_swing_review_2026-12-03.csv",
        "","Reproducir: py -3 fede_b2026_structure_poi_adjudication_packet.py."]
    OUT_MD.write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2,ensure_ascii=False))
    print(events[["trading_date","direction","weekly_bar_count","candidate_structure_range_pairs","conservative_fvg_poi_evidence_candidates"]].to_string(index=False))
    return 0

if __name__=="__main__":
    raise SystemExit(write_report())
