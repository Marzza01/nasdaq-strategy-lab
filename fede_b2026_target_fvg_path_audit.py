"""Causal target inventory and FVG-path sensitivity for Fede B-2026 priority variants."""
from __future__ import annotations
from datetime import date
import json
from pathlib import Path
import pandas as pd
from fede_2026_ifvg import detect_fvgs, fvgs_on_path, fvg_mitigation_status
from fede_full_session_data import load_symbol, session_open_for
from fede_b2026_priority_chronology_audit import parse_ts

ROOT=Path(__file__).resolve().parent
REPORTS=ROOT/"reports"
CHRON=REPORTS/"fede_b2026_priority_chronology_audit_2026-11-30.csv"
CONTEXT=REPORTS/"fede_b2026_priority_event_time_context_2026-11-30.csv"
EXECUTION=REPORTS/"fede_b2026_priority_execution_path_audit_2026-11-30.csv"
HISTORY=REPORTS/"fede_b2026_liquidity_history_audit_2026-12-03.csv"
OUT_TARGETS=REPORTS/"fede_b2026_target_inventory_2026-12-03.csv"
OUT_PATH=REPORTS/"fede_b2026_target_fvg_path_audit_2026-12-03.csv"
OUT_JSON=REPORTS/"fede_b2026_target_fvg_path_audit_2026-12-03.json"
OUT_MD=ROOT/"FEDE_B2026_TARGET_FVG_PATH_AUDIT_2026-12-03.md"
TIMEFRAMES=(1,2,3,5,15)
LONG_TARGETS=("prev_day_high","prev_week_high")
SHORT_TARGETS=("prev_day_low","prev_week_low")

def directional_candidates(direction,current_price,context):
    """Mirror the existing proxy generator: prior-day/week highs for longs, lows for shorts."""
    names=LONG_TARGETS if direction=="long" else SHORT_TARGETS if direction=="short" else None
    if names is None:raise ValueError("direction must be long or short")
    out=[]
    for name in names:
        value=context.get(name)
        if value is None or pd.isna(value):continue
        value=float(value)
        favorable=value>current_price if direction=="long" else value<current_price
        if favorable:out.append(dict(name=name,price=value,distance=abs(value-current_price)))
    return sorted(out,key=lambda x:x["distance"])

def touch_before_entry(closed,target,direction):
    """A target touch is recorded as data, not automatically treated as a strategy veto."""
    mask=closed.high.ge(target) if direction=="long" else closed.low.le(target)
    hits=closed.index[mask]
    return dict(touched=bool(len(hits)),minutes=int(mask.sum()),
        first_available_at=(hits[0]+pd.Timedelta(minutes=1)).isoformat() if len(hits) else None)

def build_bars(closed,minutes):
    whole=len(closed)//minutes*minutes
    if whole<3*minutes:raise ValueError("insufficient complete bars for three-candle FVG")
    candles=closed.iloc[:whole].resample(f"{minutes}min",origin=closed.index[0]).agg(
        {"open":"first","high":"max","low":"min","close":"last"})
    if candles.empty or candles.isna().any().any():raise ValueError("incomplete resampled bars")
    bars=[dict(timestamp=ts.to_pydatetime(),open=float(r.open),high=float(r.high),
        low=float(r.low),close=float(r.close)) for ts,r in candles.iterrows()]
    return candles,bars

def path_counts(closed,minutes,target):
    candles,bars=build_bars(closed,minutes)
    asof=len(bars)-1
    zones=fvgs_on_path(detect_fvgs(bars,timeframe_minutes=minutes),
        float(closed.close.iloc[-1]),float(target),as_of_index=asof)
    details=[]
    for z in zones:
        state=fvg_mitigation_status(z,bars,as_of_index=asof)
        details.append(dict(created_available_at=(candles.index[z.created_index]+pd.Timedelta(minutes=minutes)).isoformat(),
            direction="bullish" if z.direction>0 else "bearish",lower=float(z.lower),upper=float(z.upper),
            touched=bool(state["touched"]),fully_filled=bool(state["fully_filled"])))
    return dict(path_timeframe_minutes=minutes,closed_bar_count=len(bars),
        last_complete_bar_end=(candles.index[-1]+pd.Timedelta(minutes=minutes)).isoformat(),
        geometric_count=len(zones),untouched_count=sum(not z["touched"] for z in details),
        not_fully_filled_count=sum(not z["fully_filled"] for z in details),zones=details)

def build_report():
    chronology=pd.read_csv(CHRON)
    context=pd.read_csv(CONTEXT).set_index("sweep_group_id")
    execution=pd.read_csv(EXECUTION)
    history=pd.read_csv(HISTORY)
    if len(chronology)!=7 or chronology.sweep_group_id.nunique()!=6:
        raise ValueError("expected seven timeframe variants across six unique sweep groups")
    if len(execution)!=7 or execution.event_id.duplicated().any():raise ValueError("execution-path variant mismatch")
    if history.event_id.duplicated().any():raise ValueError("liquidity history event IDs must be unique")
    minute,_=load_symbol("MNQ")
    minute["timestamp_local"]=pd.to_datetime(minute.timestamp_local)
    minute=minute.set_index("timestamp_local").sort_index()
    target_rows=[];path_rows=[]
    for event in chronology.to_dict("records"):
        event_id=str(event["event_id"]);group=str(event["sweep_group_id"])
        if group not in context.index:raise ValueError(f"{event_id}: missing prior context")
        ctx=context.loc[group]
        if isinstance(ctx,pd.DataFrame):raise ValueError(f"{group}: duplicate context group")
        exec_rows=execution.loc[execution.event_id.eq(event_id)]
        if len(exec_rows)!=1:raise ValueError(f"{event_id}: expected one execution path row")
        ex=exec_rows.iloc[0]
        cutoff=parse_ts(event["ifvg_available_at_et"])
        start=session_open_for(date.fromisoformat(str(event["trading_date"])))
        closed=minute.loc[(minute.index>=start)&(minute.index<cutoff)].copy()
        expected=pd.date_range(start,cutoff,freq="min",inclusive="left")
        if cutoff!=cutoff.floor("min") or not closed.index.equals(expected):
            raise ValueError(f"{event_id}: incomplete or non-contiguous 1m history")
        current=float(closed.close.iloc[-1])
        inversion=float(ex.entry_ifvg_inversion_close)
        if abs(current-inversion)>1e-8:raise ValueError(f"{event_id}: 1m close differs from IFVG inversion close")
        direction=str(event["candidate_trade_direction"])
        candidates=directional_candidates(direction,current,ctx.to_dict())
        if not candidates:raise ValueError(f"{event_id}: no favorable prior-day/week target candidate")
        proxy_name=str(event["candidate_target_name_proxy"]);proxy_price=float(event["candidate_target_price_proxy"])
        expected_proxy=candidates[0]
        if proxy_name!=expected_proxy["name"] or abs(proxy_price-expected_proxy["price"])>1e-8:
            raise ValueError(f"{event_id}: target proxy no longer matches nearest favorable prior-day/week level")
        source_history=history.loc[history.event_id.eq(event_id)]
        if len(source_history)!=1:raise ValueError(f"{event_id}: missing existing target-history audit row")
        source_history=source_history.iloc[0]
        for candidate in candidates:
            touch=touch_before_entry(closed,candidate["price"],direction)
            selected=candidate["name"]==proxy_name
            target_rows.append(dict(event_id=event_id,sweep_group_id=group,is_primary_variant=bool(ex.is_primary_review_variant),trading_date=event["trading_date"],
                decision_et=cutoff.isoformat(),direction=direction,ifvg_close=current,
                target_name=candidate["name"],target_price=candidate["price"],distance_points=candidate["distance"],
                rank_by_distance=1+candidates.index(candidate),selected_proxy=selected,
                proxy_selection_matches_existing_generator=True,target_touched_before_ifvg=touch["touched"],
                target_touched_minutes_before_ifvg=touch["minutes"],first_target_touch_available_at=touch["first_available_at"],
                is_swept_source_level=candidate["name"]==event["level_name"],
                target_already_consumed_flag="manual_reassessment_required" if touch["touched"] else "not_touched_in_observed_session"))
            for tf in TIMEFRAMES:
                counts=path_counts(closed,tf,candidate["price"])
                path_rows.append(dict(event_id=event_id,sweep_group_id=group,is_primary_variant=bool(ex.is_primary_review_variant),trading_date=event["trading_date"],
                    decision_et=cutoff.isoformat(),direction=direction,ifvg_timeframe_minutes=int(event["ifvg_timeframe_minutes"]),
                    target_name=candidate["name"],target_price=candidate["price"],distance_points=candidate["distance"],
                    selected_proxy=selected,target_touched_before_ifvg=touch["touched"],**{k:v for k,v in counts.items() if k!="zones"},
                    exactly_one_geometric_fvg=counts["geometric_count"]==1,
                    exactly_one_untouched_fvg=counts["untouched_count"]==1,
                    exactly_one_not_fully_filled_fvg=counts["not_fully_filled_count"]==1,
                    visual_clarity_adjudicated=False,source_rule_pass=False,zones_json=json.dumps(counts["zones"],separators=(",",":"))))
                if selected and tf==int(event["ifvg_timeframe_minutes"]):
                    checks={"geometric_count":int(event["fvg_path_count_geometric"]),
                        "untouched_count":int(event["fvg_path_count_untouched_proxy"]),
                        "not_fully_filled_count":int(event["fvg_path_count_not_fully_filled_proxy"])}
                    actual={k:counts[k] for k in checks}
                    if actual!=checks:raise ValueError(f"{event_id}: source-timeframe path counts mismatch {actual} != {checks}")
                    expected_touch=int(source_history.target_reached_minutes_through_decision)>0
                    if touch["touched"]!=expected_touch:
                        raise ValueError(f"{event_id}: target touch differs from existing liquidity history audit")
                    if touch["first_available_at"] and str(source_history.first_target_reached_available_et)!=touch["first_available_at"]:
                        raise ValueError(f"{event_id}: first target touch timestamp mismatch")
    targets=pd.DataFrame(target_rows)
    paths=pd.DataFrame(path_rows)
    source_tf=paths.loc[paths.selected_proxy & paths.path_timeframe_minutes.eq(paths.ifvg_timeframe_minutes)].copy()
    if len(source_tf)!=7:raise ValueError("expected one source-timeframe proxy row per variant")
    primary=source_tf.loc[source_tf.is_primary_variant]
    july_alt=targets.loc[(targets.trading_date.astype(str)=="2026-07-31") & (targets.target_name=="prev_week_high")]
    july_paths=paths.loc[(paths.trading_date.astype(str)=="2026-07-31") & (paths.target_name=="prev_week_high")]
    if len(july_alt)!=1 or len(july_paths)!=len(TIMEFRAMES):raise ValueError("July 31 next-target sensitivity missing")
    summary=dict(status="causal_target_and_fvg_sensitivity_review_only",
        unique_sweep_groups=int(chronology.sweep_group_id.nunique()),timeframe_variants=len(chronology),
        directional_prior_day_week_targets=len(targets),favorable_target_path_combinations=len(paths),
        all_proxy_selections_match_existing_directional_generator=True,
        all_source_timeframe_counts_reconcile=True,
        proxy_targets_already_touched_before_ifvg=int(targets.loc[targets.selected_proxy,"target_touched_before_ifvg"].sum()),
        touched_proxy_events=targets.loc[targets.selected_proxy & targets.target_touched_before_ifvg,["event_id","first_target_touch_available_at"]].to_dict("records"),
        source_timeframe_variants_with_exactly_one_geometric_fvg=int(source_tf.exactly_one_geometric_fvg.sum()),
        source_timeframe_variants_with_exactly_one_untouched_fvg=int(source_tf.exactly_one_untouched_fvg.sum()),
        source_timeframe_variants_with_exactly_one_not_fully_filled_fvg=int(source_tf.exactly_one_not_fully_filled_fvg.sum()),
        primary_unique_sweeps_with_exactly_one_untouched_fvg=int(primary.exactly_one_untouched_fvg.sum()),
        alternative_same_sweep_variants=int((~source_tf.event_id.isin(primary.event_id)).sum()),
        july31_next_same_side_target=dict(name="prev_week_high",price=float(july_alt.iloc[0].target_price),
            already_touched_before_ifvg=bool(july_alt.iloc[0].target_touched_before_ifvg),
            geometric_counts={str(int(r.path_timeframe_minutes)):int(r.geometric_count) for r in july_paths.itertuples()},
            untouched_counts={str(int(r.path_timeframe_minutes)):int(r.untouched_count) for r in july_paths.itertuples()},
            exactly_one_untouched_timeframes=[int(r.path_timeframe_minutes) for r in july_paths.itertuples() if r.exactly_one_untouched_fvg]),
        visual_clarity_adjudications=0,target_adjudications=0,signals=0,backtest_trades=0,
        target_candidate_universe=["previous_day_high/low","previous_week_high/low"],
        target_candidate_universe_complete=False,automatic_target_reselection=False,
        interpretation_limits=[
            "The existing proxy generator chooses the nearest favorable prior-day/week high for longs or low for shorts. This is an engineering proxy, not Fede's full discretionary relevant-liquidity selection.",
            "A target touched before IFVG availability is flagged for human reassessment; it is not automatically replaced or treated as a source-confirmed invalidation.",
            "FVG counts are geometric intersections. Untouched and not-fully-filled are separate engineering sensitivities; the source does not define clear FVG with either exact algorithm.",
            "Exactly one geometric/untouched FVG is not a source-rule pass. Visual clarity, relevance, POI, and target choice remain human adjudications.",
            "The two September 25 variants are one sweep group and one opportunity, not independent trades.",
            "No backtest, optimization, signal, P&L, or live action is performed."
        ])
    return targets,paths,summary

def write_report():
    targets,paths,summary=build_report()
    targets.to_csv(OUT_TARGETS,index=False,lineterminator="\n")
    paths.to_csv(OUT_PATH,index=False,lineterminator="\n")
    OUT_JSON.write_text(json.dumps(summary,indent=2,ensure_ascii=False)+chr(10),encoding="utf-8")
    lines=["# Fede B-2026 - auditoria causal de objetivos y FVG en el recorrido","",
        "Fecha: 2026-12-03","",
        f"- Barridos unicos: {summary['unique_sweep_groups']}",
        f"- Variantes temporales: {summary['timeframe_variants']}",
        f"- Objetivos direccionales dia/semana: {summary['directional_prior_day_week_targets']}",
        f"- Combinaciones objetivo-temporalidad: {summary['favorable_target_path_combinations']}",
        f"- Proxies que ya habian sido alcanzados antes del IFVG: {summary['proxy_targets_already_touched_before_ifvg']}",
        f"- Variantes con exactamente un FVG geometrico: {summary['source_timeframe_variants_with_exactly_one_geometric_fvg']}/7",
        f"- Variantes con exactamente un FVG sin tocar (proxy): {summary['source_timeframe_variants_with_exactly_one_untouched_fvg']}/7",
        f"- Variantes con exactamente un FVG no rellenado por completo (proxy): {summary['source_timeframe_variants_with_exactly_one_not_fully_filled_fvg']}/7",
        "","## Seleccion del objetivo","",
        "| Fecha | Variante | Direccion | Proxy | Distancia | Ranking | Alcanzado antes del IFVG | Primer toque ET |",
        "|---|---|---|---:|---:|---:|---|---|"]
    selected=targets.loc[targets.selected_proxy].sort_values(["trading_date","is_primary_variant"],ascending=[True,False])
    for r in selected.itertuples():
        variant="Primaria" if r.is_primary_variant else "Alternativa"
        first=r.first_target_touch_available_at if pd.notna(r.first_target_touch_available_at) else "-"
        status="Si" if r.target_touched_before_ifvg else "No"
        lines.append(f"| {r.trading_date} | {variant} | {r.direction} | {r.target_name} {r.target_price:.2f} | {r.distance_points:.2f} | {r.rank_by_distance} | {status} | {first} |")
    lines += ["","## Single FVG: sensibilidad por temporalidad","",
        "| Fecha | Variante | TF candidato | TF recorrido | Objetivo | Geometricos | Sin tocar | No rellenados |",
        "|---|---|---:|---:|---|---:|---:|---:|"]
    for r in paths.loc[paths.selected_proxy].itertuples():
        variant="Primaria" if r.is_primary_variant else "Alternativa"
        lines.append(f"| {r.trading_date} | {variant} | {r.ifvg_timeframe_minutes}m | {r.path_timeframe_minutes}m | {r.target_name} | {r.geometric_count} | {r.untouched_count} | {r.not_fully_filled_count} |")
    j=summary["july31_next_same_side_target"]
    lines += ["","## Sensibilidad del objetivo alternativo del 31-jul","",
        f"El siguiente nivel favorable es {j['name']} {j['price']:.2f}; no habia sido tocado antes del IFVG. Los FVG geometricos en el recorrido son {j['geometric_counts']} y los no tocados son {j['untouched_counts']}. Ninguna de las cinco temporalidades produce exactamente un FVG no tocado bajo esta definicion de ingenieria. No se cambia el objetivo ni se descarta el caso automaticamente; requiere revision visual y de relevancia de liquidez.",
        "","## Limites y decisiones pendientes",""]+[f"- {x}" for x in summary["interpretation_limits"]]
    lines += ["","## Reproduccion","",
        "py -3 fede_b2026_target_fvg_path_audit.py","",
        "No se relleno ninguna etiqueta de adjudicacion manual. El 31-jul requiere revisar el objetivo porque ya habia sido tocado a las 18:03 ET del inicio de la sesion electr?nica anterior; no se sustituye automaticamente por PWH."]
    OUT_MD.write_text("\n".join(lines)+chr(10),encoding="utf-8")
    print(json.dumps(summary,indent=2,ensure_ascii=False))
    print(selected[["trading_date","direction","target_name","target_price","distance_points","target_touched_before_ifvg","first_target_touch_available_at","rank_by_distance"]].to_string(index=False))
    return 0

if __name__=="__main__":
    raise SystemExit(write_report())
