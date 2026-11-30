"""Causal post-IFVG path diagnostics for the six unique Fede B-2026 events.

Research only: no setup adjudication, signal, broker fill, P&L or live order.
"""
from __future__ import annotations
import hashlib
import json
from datetime import time
from pathlib import Path
from typing import Any
import pandas as pd
from fede_full_session_data import load_symbol

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
DERIVED = ROOT / "data" / "derived" / "fede_full_session"
AUDIT = REPORTS / "fede_b2026_priority_reclaim_latency_audit_2026-11-29.csv"
PACKET = REPORTS / "fede_b2026_manual_adjudication_packet_6_unique_2026-11-30.csv"
TARGET_2X2 = REPORTS / "fede_b2026_alternative_liquidity_targets_132.csv"
TARGET_1X1 = REPORTS / "fede_b2026_alternative_liquidity_targets_1x1_132.csv"
OUT_CSV = REPORTS / "fede_b2026_priority_execution_path_audit_2026-11-30.csv"
OUT_JSON = REPORTS / "fede_b2026_priority_execution_path_summary_2026-11-30.json"
OUT_MD = ROOT / "FEDE_B2026_PRIORITY_EXECUTION_PATH_AUDIT_2026-11-30.md"
NY, TICK = "America/New_York", 0.25
WINDOW_ENDS = {"asia": time(9, 30), "ny_am": time(11, 0)}


def aware(value: Any, label: str) -> pd.Timestamp:
    stamp = pd.Timestamp(value)
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise ValueError(f"{label} must be timezone-aware")
    return stamp.tz_convert(NY)


def price_tick(value: Any, label: str) -> float:
    price = float(value)
    if not pd.notna(price) or price <= 0:
        raise ValueError(f"{label} must be a positive finite price")
    ticks = round(price / TICK)
    if abs(ticks * TICK - price) > 1e-8:
        raise ValueError(f"{label} is not aligned to the MNQ {TICK} tick")
    return price


def normalize_window(value: Any) -> str | None:
    raw = str(value or "").lower()
    if "outside" in raw:
        return None
    if "asia" in raw:
        return "asia"
    if "ny_am" in raw:
        return "ny_am"
    return None


def first_touch(path: pd.DataFrame, level: float, side: int, kind: str):
    """Return first 1m OHLC bar touching a target or adverse stop."""
    if kind not in {"target", "stop"} or side not in {-1, 1}:
        raise ValueError("invalid touch kind or trade side")
    if kind == "target":
        mask = pd.to_numeric(path.high) >= level if side == 1 else pd.to_numeric(path.low) <= level
    else:
        mask = pd.to_numeric(path.low) <= level if side == 1 else pd.to_numeric(path.high) >= level
    hit = path.loc[mask]
    if hit.empty:
        return None
    row = hit.iloc[0]
    start = pd.Timestamp(row.timestamp_local)
    opening = float(row.open)
    if kind == "target":
        gap = opening >= level if side == 1 else opening <= level
    else:
        gap = opening <= level if side == 1 else opening >= level
    return {
        "bar_start": start.isoformat(),
        "bar_end": (start + pd.Timedelta(minutes=1)).isoformat(),
        "open": opening, "high": float(row.high), "low": float(row.low),
        "close": float(row.close), "gap_at_open": bool(gap),
        "precision": "1m_bar_interval_not_intrabar_timestamp",
    }


def pair_outcome(stop_hit, target_hit) -> str:
    if stop_hit is None and target_hit is None:
        return "neither_touched_by_window_end"
    if stop_hit is None:
        return "target_touched_stop_not_touched"
    if target_hit is None:
        return "stop_touched_target_not_touched"
    st, tt = pd.Timestamp(stop_hit["bar_start"]), pd.Timestamp(target_hit["bar_start"])
    if st < tt:
        return "stop_before_target"
    if tt < st:
        return "target_before_stop"
    return "same_minute_intrabar_order_ambiguous"


def excursions(path: pd.DataFrame, entry: float, side: int) -> dict:
    if path.empty:
        raise ValueError("path cannot be empty")
    highs, lows = pd.to_numeric(path.high), pd.to_numeric(path.low)
    if side == 1:
        mfe_idx, mae_idx = highs.idxmax(), lows.idxmin()
        mfe, mae = float(highs.loc[mfe_idx]) - entry, entry - float(lows.loc[mae_idx])
    else:
        mfe_idx, mae_idx = lows.idxmin(), highs.idxmax()
        mfe, mae = entry - float(lows.loc[mfe_idx]), float(highs.loc[mae_idx]) - entry
    return {
        "mfe_points_from_ifvg_close": round(max(0.0, mfe), 2),
        "mfe_bar_start": pd.Timestamp(path.loc[mfe_idx, "timestamp_local"]).isoformat(),
        "mae_points_from_ifvg_close": round(max(0.0, mae), 2),
        "mae_bar_start": pd.Timestamp(path.loc[mae_idx, "timestamp_local"]).isoformat(),
    }


def load_frames(one_minute: pd.DataFrame) -> dict[int, pd.DataFrame]:
    frames = {1: one_minute.copy()}
    for tf in (5, 15):
        frame = pd.read_parquet(DERIVED / f"MNQ_{tf}m.parquet")
        frame = frame.loc[frame.complete.astype(bool)].copy()
        frame["timestamp_local"] = pd.to_datetime(frame.timestamp, utc=True).dt.tz_convert(NY)
        frame["bucket_end_local"] = pd.to_datetime(frame.bucket_end, utc=True).dt.tz_convert(NY)
        frame["trading_date"] = frame.trading_date.astype(str)
        frames[tf] = frame
    return frames


def source_bar(frames, tf: int, date: str, start: pd.Timestamp) -> dict:
    frame = frames[tf]
    found = frame.loc[(frame.trading_date.astype(str) == date) & (frame.timestamp_local == start)]
    if len(found) != 1:
        raise ValueError(f"expected one complete {tf}m bar at {start}, got {len(found)}")
    row = found.iloc[0]
    end = start + pd.Timedelta(minutes=1) if tf == 1 else pd.Timestamp(row.bucket_end_local)
    result = {
        "start": start, "end": end,
        "open": price_tick(row.open, "source open"),
        "high": price_tick(row.high, "source high"),
        "low": price_tick(row.low, "source low"),
        "close": price_tick(row.close, "source close"),
    }
    if not result["low"] <= min(result["open"], result["close"]) <= max(result["open"], result["close"]) <= result["high"]:
        raise ValueError(f"invalid OHLC in {tf}m bar at {start}")
    return result


def research_target(frame, event_id, event_time, entry, side, label):
    if event_id not in frame.index:
        return None
    row = frame.loc[event_id]
    if isinstance(row, pd.DataFrame):
        raise ValueError(f"duplicate {label} target rows for {event_id}")
    raw_price = row.get("target_proxy_price")
    if str(row.get("target_research_status", "")) == "no_eligible_pre_event_target" or pd.isna(raw_price):
        return None
    price = price_tick(raw_price, f"{label} target")
    raw_source = row.get("target_proxy_source_time")
    if pd.isna(raw_source) or not str(raw_source).strip():
        raise ValueError(f"{event_id}: {label} target has no source timestamp")
    source_time = aware(raw_source, f"{label} target source time")
    if source_time > event_time:
        raise ValueError(f"{event_id}: {label} target uses future information")
    if (price - entry) * side <= 0:
        return None
    return {
        "name": str(row.get("target_proxy_type", label)),
        "price": price, "source_time": source_time.isoformat(),
        "source_is_pre_entry": True,
    }


def pair_metrics(entry, stop_name, stop_price, stop_hit, targets, target_hits):
    result, risk = {}, abs(entry - stop_price)
    for target_key, target in targets.items():
        prefix = f"{stop_name}__{target_key}"
        if target is None:
            result[f"{prefix}__outcome"] = "target_unavailable_or_not_pre_entry"
            result[f"{prefix}__planned_rr_proxy"] = None
            continue
        result[f"{prefix}__planned_rr_proxy"] = round(abs(target["price"] - entry) / risk, 4) if risk else None
        result[f"{prefix}__outcome"] = pair_outcome(stop_hit, target_hits[target_key])
        result[f"{prefix}__stop_touch_et"] = stop_hit["bar_start"] if stop_hit else None
        result[f"{prefix}__target_touch_et"] = target_hits[target_key]["bar_start"] if target_hits[target_key] else None
    return result


def build_path_audit():
    audit = pd.read_csv(AUDIT)
    packet = pd.read_csv(PACKET)
    t2 = pd.read_csv(TARGET_2X2).set_index("event_id")
    t1 = pd.read_csv(TARGET_1X1).set_index("event_id")
    minute, source_summary = load_symbol("MNQ")
    minute["timestamp_local"] = pd.to_datetime(minute.timestamp_local)
    minute["trading_date"] = minute.trading_date.astype(str)
    frames = load_frames(minute)

    event_groups = {}
    for item in packet.to_dict(orient="records"):
        for event_id in str(item["source_event_ids"]).split(";"):
            event_groups[event_id] = (item["sweep_group_id"], item["event_id"])

    rows = []
    for event in audit.to_dict(orient="records"):
        event_id, date = str(event["event_id"]), str(event["trading_date"])
        if event_id not in event_groups:
            raise ValueError(f"{event_id} missing from deduplicated packet")
        group_id, primary_id = event_groups[event_id]
        tf = int(event["ifvg_timeframe_minutes"])
        side = 1 if str(event["candidate_trade_direction"]).lower() == "long" else -1
        if str(event["candidate_trade_direction"]).lower() not in {"long", "short"}:
            raise ValueError(f"{event_id}: invalid direction")
        event_time = aware(event["ifvg_available_at_et"], f"{event_id} IFVG availability")
        entry = price_tick(event["ifvg_inversion_close"], f"{event_id} IFVG close")
        window = normalize_window(event["ifvg_window"])
        if window not in WINDOW_ENDS:
            raise ValueError(f"{event_id}: IFVG outside strategy windows")
        sweep_same = normalize_window(event["penetration_window_by_availability"]) == window
        reclaim_same = normalize_window(event["reclaim_window"]) == window
        end = pd.Timestamp.combine(event_time.date(), WINDOW_ENDS[window]).tz_localize(NY)
        if not event_time < end:
            raise ValueError(f"{event_id}: IFVG must precede window end")

        path = minute.loc[
            (minute.trading_date == date)
            & (minute.timestamp_local >= event_time)
            & (minute.timestamp_local < end)
        ].sort_values("timestamp_local").copy()
        expected = pd.date_range(event_time, end - pd.Timedelta(minutes=1), freq="min")
        if not pd.DatetimeIndex(path.timestamp_local).equals(expected):
            raise ValueError(f"{event_id}: incomplete/non-contiguous 1m path; expected {len(expected)}, got {len(path)}")

        creator_start = aware(event["fvg_created_bar_start_et"], f"{event_id} FVG creator")
        inversion_start = event_time - pd.Timedelta(minutes=tf)
        creator = source_bar(frames, tf, date, creator_start)
        inversion = source_bar(frames, tf, date, inversion_start)
        if creator["end"] > event_time:
            raise ValueError(f"{event_id}: FVG creator bar closes after IFVG availability")
        if inversion["end"] != event_time or abs(inversion["close"] - entry) > 1e-8:
            raise ValueError(f"{event_id}: inversion bar does not reconcile to IFVG timestamp/close")

        # Two separate engineering interpretations of the source's ambiguous stop wording.
        stop_creator = price_tick(creator["high"] if side == -1 else creator["low"], "FVG creation-bar stop")
        stop_inversion = price_tick(inversion["high"] if side == -1 else inversion["low"], "IFVG inversion-bar stop")
        if (entry - stop_creator) * side <= 0 or (entry - stop_inversion) * side <= 0:
            raise ValueError(f"{event_id}: stop proxy is not beyond entry in adverse direction")

        targets = {
            "primary_previous_day_week_level": {
                "name": str(event["candidate_target_name_proxy"]),
                "price": price_tick(event["candidate_target_price_proxy"], "primary target"),
                "source_time": None, "source_is_pre_entry": True,
            },
            "nearest_2x2_pivot_proxy": research_target(t2, event_id, event_time, entry, side, "2x2"),
            "nearest_1x1_micro_pivot_proxy": research_target(t1, event_id, event_time, entry, side, "1x1"),
        }
        for name, target in targets.items():
            if target is not None and (target["price"] - entry) * side <= 0:
                raise ValueError(f"{event_id}: {name} is not favorable-side liquidity")

        stop_hits = {
            "original_fvg_creation_bar_extreme_proxy": first_touch(path, stop_creator, side, "stop"),
            "ifvg_inversion_bar_extreme_proxy": first_touch(path, stop_inversion, side, "stop"),
        }
        target_hits = {
            name: first_touch(path, target["price"], side, "target") if target else None
            for name, target in targets.items()
        }
        metrics = excursions(path, entry, side)
        next_open = price_tick(path.iloc[0].open, "next minute open")
        row = {
            "event_id": event_id, "sweep_group_id": group_id,
            "primary_review_event_id": primary_id, "is_primary_review_variant": event_id == primary_id,
            "trading_date": date, "strategy_window": window, "ifvg_timeframe_minutes": tf,
            "direction": "long" if side == 1 else "short",
            "penetration_available_at_et": event["penetration_available_at_et"],
            "penetration_window": event["penetration_window_by_availability"],
            "reclaim_available_at_et": event["reclaim_available_at_et"],
            "reclaim_window": event["reclaim_window"],
            "ifvg_available_at_et": event_time.isoformat(),
            "sweep_and_ifvg_same_window": sweep_same,
            "reclaim_and_ifvg_same_window": reclaim_same,
            "penetration_to_reclaim_minutes": float(event["penetration_to_reclaim_minutes"]),
            "reclaim_to_ifvg_minutes": float(event["reclaim_to_ifvg_minutes"]),
            "entry_ifvg_inversion_close": entry, "next_minute_open_assumption": next_open,
            "next_open_minus_ifvg_close_points": round(next_open - entry, 2),
            "window_end_et": end.isoformat(), "post_ifvg_1m_bars": len(path),
            "path_complete_to_window_end": True,
            "fvg_creator_bar_start_et": creator["start"].isoformat(),
            "fvg_creator_bar_end_et": creator["end"].isoformat(),
            "fvg_creator_bar_high": creator["high"], "fvg_creator_bar_low": creator["low"],
            "inversion_bar_start_et": inversion["start"].isoformat(),
            "inversion_bar_end_et": inversion["end"].isoformat(),
            "inversion_bar_high": inversion["high"], "inversion_bar_low": inversion["low"],
            "original_fvg_creation_bar_extreme_stop_proxy": stop_creator,
            "ifvg_inversion_bar_extreme_stop_proxy": stop_inversion,
            "original_fvg_creation_bar_stop_touch_et": stop_hits["original_fvg_creation_bar_extreme_proxy"]["bar_start"] if stop_hits["original_fvg_creation_bar_extreme_proxy"] else None,
            "ifvg_inversion_bar_stop_touch_et": stop_hits["ifvg_inversion_bar_extreme_proxy"]["bar_start"] if stop_hits["ifvg_inversion_bar_extreme_proxy"] else None,
            "primary_target_name": targets["primary_previous_day_week_level"]["name"],
            "primary_target_price": targets["primary_previous_day_week_level"]["price"],
            "primary_target_touch_et": target_hits["primary_previous_day_week_level"]["bar_start"] if target_hits["primary_previous_day_week_level"] else None,
            "nearest_2x2_target_name": targets["nearest_2x2_pivot_proxy"]["name"] if targets["nearest_2x2_pivot_proxy"] else None,
            "nearest_2x2_target_price": targets["nearest_2x2_pivot_proxy"]["price"] if targets["nearest_2x2_pivot_proxy"] else None,
            "nearest_2x2_target_source_time": targets["nearest_2x2_pivot_proxy"]["source_time"] if targets["nearest_2x2_pivot_proxy"] else None,
            "nearest_2x2_target_touch_et": target_hits["nearest_2x2_pivot_proxy"]["bar_start"] if target_hits["nearest_2x2_pivot_proxy"] else None,
            "nearest_1x1_target_name": targets["nearest_1x1_micro_pivot_proxy"]["name"] if targets["nearest_1x1_micro_pivot_proxy"] else None,
            "nearest_1x1_target_price": targets["nearest_1x1_micro_pivot_proxy"]["price"] if targets["nearest_1x1_micro_pivot_proxy"] else None,
            "nearest_1x1_target_source_time": targets["nearest_1x1_micro_pivot_proxy"]["source_time"] if targets["nearest_1x1_micro_pivot_proxy"] else None,
            "nearest_1x1_target_touch_et": target_hits["nearest_1x1_micro_pivot_proxy"]["bar_start"] if target_hits["nearest_1x1_micro_pivot_proxy"] else None,
            **metrics,
            "status": "causal_ohlc_path_diagnostic_only_not_trade",
            "manual_adjudication_required": True, "trade_signal_created": False,
            "backtest_trade_created": False, "live_trading_authorized": False,
        }
        for stop_name, stop_price in [
            ("original_fvg_creation_bar_extreme_proxy", stop_creator),
            ("ifvg_inversion_bar_extreme_proxy", stop_inversion),
        ]:
            row.update(pair_metrics(entry, stop_name, stop_price, stop_hits[stop_name], targets, target_hits))
        rows.append(row)

    result = pd.DataFrame(rows).sort_values(
        ["trading_date", "ifvg_available_at_et", "ifvg_timeframe_minutes"]
    ).reset_index(drop=True)
    summary = {
        "status": "causal_priority_execution_path_audit_complete_not_backtest",
        "unique_sweep_events": int(packet.sweep_group_id.nunique()),
        "ifvg_timeframe_variants": len(result),
        "alternative_timeframe_variants_in_same_sweep": int(result.groupby("sweep_group_id").size().gt(1).sum()),
        "variants_with_complete_1m_path_to_window_end": int(result.path_complete_to_window_end.sum()),
        "variants_with_sweep_and_ifvg_in_same_window": int(result.sweep_and_ifvg_same_window.sum()),
        "variants_with_reclaim_and_ifvg_in_same_window": int(result.reclaim_and_ifvg_same_window.sum()),
        "primary_previous_day_week_targets_touched": int(result.primary_target_touch_et.notna().sum()),
        "nearest_2x2_targets_touched": int(result.nearest_2x2_target_touch_et.notna().sum()),
        "nearest_1x1_targets_touched": int(result.nearest_1x1_target_touch_et.notna().sum()),
        "manual_adjudications_completed": 0, "trade_signals": 0, "backtest_trades": 0,
        "pnl_calculated": False, "live_trading_authorized": False,
        "source_summary": source_summary,
        "limitations": [
            "A touch inside a 1m OHLC bar is known only to that one-minute interval; intrabar order is unavailable.",
            "The two stop interpretations are sensitivity proxies, not a resolved reading of Fede's stop rule.",
            "The 2x2 and 1x1 pivots are exploratory heuristics, not confirmed Fede liquidity targets.",
            "A target touched before a stop is not a win rate or a validated strategy trade.",
            "No commissions, slippage, fills, sizing, break-even, position management or P&L are modeled.",
            "Cross-window/outside-window sweeps remain flagged and are not promoted to valid setups.",
            "Manual Daily Bias, HTF structure, POI, day quality and opportunity-model adjudication remain required.",
        ],
        "source_sha256": {
            "priority_reclaim_latency_audit": hashlib.sha256(AUDIT.read_bytes()).hexdigest(),
            "manual_adjudication_packet": hashlib.sha256(PACKET.read_bytes()).hexdigest(),
            "target_2x2_research": hashlib.sha256(TARGET_2X2.read_bytes()).hexdigest(),
            "target_1x1_research": hashlib.sha256(TARGET_1X1.read_bytes()).hexdigest(),
            "mnq_1m_source": hashlib.sha256((ROOT / "data/multialphas_sample/MNQ_1m_sample.csv").read_bytes()).hexdigest(),
        },
        "outputs": [str(OUT_CSV.relative_to(ROOT)), str(OUT_JSON.relative_to(ROOT)), str(OUT_MD.relative_to(ROOT))],
    }
    return result, summary


def render_markdown(result, summary) -> str:
    lines = [
        "# B-2026 — auditoría causal del recorrido después del IFVG", "",
        "Fecha: 2026-11-30", "", "## Resultado", "",
        f"- Eventos de liquidez únicos: {summary['unique_sweep_events']}",
        f"- Variantes IFVG revisadas: {summary['ifvg_timeframe_variants']}",
        f"- Grupos con variante temporal alternativa: {summary['alternative_timeframe_variants_in_same_sweep']}",
        f"- Recorridos 1m completos hasta el cierre de ventana: {summary['variants_with_complete_1m_path_to_window_end']}",
        f"- Sweep e IFVG dentro de la misma ventana: {summary['variants_with_sweep_and_ifvg_in_same_window']}",
        f"- Reclaim e IFVG dentro de la misma ventana: {summary['variants_with_reclaim_and_ifvg_in_same_window']}", "",
        "## Recorrido por candidato", "",
        "| Fecha | Ventana | IFVG | Sweep misma ventana | Stop FVG original | Stop inversión | Target 2x2 | Target 1x1 | MFE / MAE (pts) |",
        "|---|---|---:|---|---|---|---|---|---:|",
    ]
    def clock(value):
        return str(value)[11:16] if value is not None and not pd.isna(value) else "—"
    for row in result.to_dict(orient="records"):
        lines.append(
            f"| {row['trading_date']} | {row['strategy_window']} | {row['ifvg_timeframe_minutes']}m {clock(row['ifvg_available_at_et'])} | "
            f"{'Sí' if row['sweep_and_ifvg_same_window'] else 'No'} | "
            f"{clock(row['original_fvg_creation_bar_stop_touch_et'])} | {clock(row['ifvg_inversion_bar_stop_touch_et'])} | "
            f"{clock(row['nearest_2x2_target_touch_et'])} | {clock(row['nearest_1x1_target_touch_et'])} | "
            f"{row['mfe_points_from_ifvg_close']:.2f} / {row['mae_points_from_ifvg_close']:.2f} |"
        )
    lines += [
        "", "## Lectura de los tres casos de prioridad 1", "",
        "| Fecha | 2x2 + stop FVG original | 1x1 + stop FVG original |",
        "|---|---|---|",
    ]
    priority = result[result.trading_date.isin({"2026-06-03", "2026-10-07", "2026-10-14"}) & result.is_primary_review_variant]
    for row in priority.to_dict(orient="records"):
        lines.append(
            f"| {row['trading_date']} | {row['original_fvg_creation_bar_extreme_proxy__nearest_2x2_pivot_proxy__outcome']} | "
            f"{row['original_fvg_creation_bar_extreme_proxy__nearest_1x1_micro_pivot_proxy__outcome']} |"
        )
    lines += [
        "", "## R:R geométrico de los pivotes (solo proxy)", "",
        "| Fecha | 2x2 / stop FVG | 2x2 / stop inversión | 1x1 / stop FVG | 1x1 / stop inversión |",
        "|---|---:|---:|---:|---:|",
    ]
    priority_rows = result[result["is_primary_review_variant"]].to_dict(orient="records")
    for row in priority_rows:
        def rr(field):
            value = row.get(field)
            return f"{float(value):.2f}" if value is not None and not pd.isna(value) else "—"
        lines.append(
            f"| {row['trading_date']} | "
            f"{rr('original_fvg_creation_bar_extreme_proxy__nearest_2x2_pivot_proxy__planned_rr_proxy')} | "
            f"{rr('ifvg_inversion_bar_extreme_proxy__nearest_2x2_pivot_proxy__planned_rr_proxy')} | "
            f"{rr('original_fvg_creation_bar_extreme_proxy__nearest_1x1_micro_pivot_proxy__planned_rr_proxy')} | "
            f"{rr('ifvg_inversion_bar_extreme_proxy__nearest_1x1_micro_pivot_proxy__planned_rr_proxy')} |"
        )
    lines += [
        "", "Estos cocientes comparan distancias entre niveles candidatos; no son R realizados ni consideran costos, fills o reglas de gestión.", "",
        "## Hallazgos", "",
        "- 03/06: ambos stops de referencia se tocaron antes del cierre de NY AM; los pivotes 2x2/1x1 seleccionados no fueron alcanzados.",
        "- 07/10: ambos stops se tocaron antes del objetivo micro 1x1; el objetivo 2x2 no fue alcanzado.",
        "- 14/10: el pivote 2x2/1x1 de 30,615 se tocó antes de ambos stops. Es el caso más interesante para revisión manual, no una operación aprobada.",
        "- 31/07: el objetivo 1x1 se tocó, pero la distancia al stop proxy es muy grande frente al objetivo.",
        "- 07/08 y 25/09: los barridos y las señales IFVG no comparten la misma ventana; no se promueven a setups válidos por un toque posterior.",
        "- 25/09: 5m y 15m son variantes de un solo barrido. El pivote tocado tras 5m ya no estaba disponible como objetivo para la variante 15m posterior.",
        "", "## Precauciones", "",
        "- Los extremos de la vela original que formó el FVG y de la vela de inversión son dos lecturas distintas del stop; la fuente no ha sido resuelta visualmente.",
        "- Los pivotes 2x2 y 1x1 son heurísticas geométricas, no objetivos oficiales adjudicados por Fede.",
        "- Un toque dentro de una vela de un minuto no ofrece el orden intrabar exacto. Si stop y objetivo coinciden en la misma vela, el resultado se marca ambiguo.",
        "- MFE/MAE describen el recorrido completo y pueden ocurrir después de que un stop hipotético habría cerrado la operación. No son P&L.",
        "- No se aplican break-even, comisiones, slippage, fills ni tamaño de contrato.",
        "- Ningún candidato se adjudica automáticamente; no se crea señal ni operación de backtest.", "",
        "## Archivos", "",
        f"- {OUT_CSV.relative_to(ROOT)}", f"- {OUT_JSON.relative_to(ROOT)}",
        "- fede_b2026_priority_execution_path_audit.py",
        "- test_fede_b2026_priority_execution_path_audit.py", "",
    ]
    return "\n".join(lines)


def main() -> int:
    result, summary = build_path_audit()
    result.to_csv(OUT_CSV, index=False)
    OUT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_markdown(result, summary), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    cols = [
        "trading_date", "ifvg_timeframe_minutes", "ifvg_available_at_et",
        "sweep_and_ifvg_same_window", "original_fvg_creation_bar_stop_touch_et",
        "ifvg_inversion_bar_stop_touch_et", "nearest_2x2_target_touch_et",
        "nearest_1x1_target_touch_et", "mfe_points_from_ifvg_close", "mae_points_from_ifvg_close",
    ]
    print(result[cols].to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
