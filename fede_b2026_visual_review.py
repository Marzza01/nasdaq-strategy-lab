"""Build a source-aware SVG review pack for Fede B-2026 structural candidates.

This module adds timing diagnostics and visual evidence only. It does not infer
Daily Bias, setup validity, POI relevance, or a trade signal.
"""
from __future__ import annotations

from datetime import time, timedelta
from html import escape
import json
from pathlib import Path
from typing import Any

import pandas as pd

from fede_full_session_data import load_symbol, ROOT

DERIVED = ROOT / "data" / "derived" / "fede_full_session"
OUT = ROOT / "reports" / "fede_b2026_visual_review"
EVENTS = DERIVED / "MNQ_B2026_event_review_candidates.parquet"
NY = "America/New_York"

ANNOTATION_FIELDS = [
    "daily_bias_direction",
    "trade_direction",
    "day_conditions_good",
    "higher_timeframe_clear",
    "liquidity_context_confirmed",
    "ifvg_confirmed",
    "clear_liquidity_target",
    "single_clear_fvg_on_path",
    "manipulation_opportunity_present",
    "manipulation_sweep_confirmed",
    "manipulation_poi_reaction_confirmed",
    "continuation_opportunity_present",
    "opening_expansion_confirmed",
    "continuation_pullback_to_poi_confirmed",
    "pullback_opportunity_present",
    "pullback_meaningful_zone_confirmed",
    "pullback_model_confirmation",
]


def _local(value: Any) -> pd.Timestamp:
    stamp = pd.Timestamp(value)
    if stamp.tzinfo is None:
        raise ValueError("All review timestamps must be timezone-aware")
    return stamp.tz_convert(NY)


def _time_text(value: Any) -> str:
    return _local(value).strftime("%Y-%m-%d %H:%M:%S ET")


def _age_bucket(minutes: float) -> str:
    if minutes < 0:
        return "created_after_sweep"
    if minutes <= 15:
        return "0_to_15m_before_sweep"
    if minutes <= 60:
        return "15_to_60m_before_sweep"
    return "over_60m_before_sweep"


def load_source_frames() -> tuple[pd.DataFrame, dict[int, pd.DataFrame], dict[int, pd.DataFrame], pd.DataFrame]:
    raw, _ = load_symbol("MNQ")
    raw = raw.sort_values("timestamp_utc").reset_index(drop=True)
    raw["trading_date"] = raw["trading_date"].astype(str)
    raw["timestamp_local"] = pd.to_datetime(raw["timestamp_local"])

    candidate_frames: dict[int, pd.DataFrame] = {1: raw}
    htf_frames: dict[int, pd.DataFrame] = {}
    for timeframe in (5, 15):
        frame = pd.read_parquet(DERIVED / f"MNQ_{timeframe}m.parquet")
        frame = frame.loc[frame["complete"].fillna(False).astype(bool)].copy()
        frame["trading_date"] = frame["trading_date"].astype(str)
        frame["timestamp_local"] = pd.to_datetime(frame["timestamp"], utc=True).dt.tz_convert(NY)
        frame["bucket_end_local"] = pd.to_datetime(frame["bucket_end"], utc=True).dt.tz_convert(NY)
        candidate_frames[timeframe] = frame.sort_values("timestamp_local").reset_index(drop=True)

    for timeframe in (15, 60, 240):
        frame = pd.read_parquet(DERIVED / f"MNQ_{timeframe}m.parquet")
        frame = frame.loc[frame["complete"].fillna(False).astype(bool)].copy()
        frame["trading_date"] = frame["trading_date"].astype(str)
        frame["timestamp_local"] = pd.to_datetime(frame["timestamp"], utc=True).dt.tz_convert(NY)
        frame["bucket_end_local"] = pd.to_datetime(frame["bucket_end"], utc=True).dt.tz_convert(NY)
        htf_frames[timeframe] = frame.sort_values("bucket_end_local").reset_index(drop=True)

    daily = pd.read_parquet(DERIVED / "MNQ_daily_context.parquet")
    daily["trading_date"] = daily["trading_date"].astype(str)
    return raw, candidate_frames, htf_frames, daily


def enrich_event_timing(
    events: pd.DataFrame, candidate_frames: dict[int, pd.DataFrame]
) -> pd.DataFrame:
    """Resolve IFVG creation and inversion bars; no maximum age is imposed."""
    rows = []
    for event in events.to_dict("records"):
        timeframe = int(event["candidate_timeframe_minutes"])
        if timeframe not in candidate_frames:
            raise ValueError(f"Missing candidate bars for {timeframe}m")
        frame = candidate_frames[timeframe]
        group = frame.loc[frame["trading_date"] == str(event["trading_date"])].sort_values(
            "timestamp_local"
        ).reset_index(drop=True)
        created_index = int(event["ifvg_created_index"])
        inverted_index = int(event["ifvg_inverted_index"])
        if created_index < 0 or inverted_index < 0 or max(created_index, inverted_index) >= len(group):
            raise ValueError(f"IFVG index out of range for {event['event_id']}")
        if created_index >= inverted_index:
            raise ValueError(f"IFVG creation must precede inversion for {event['event_id']}")

        created = pd.Timestamp(group.iloc[created_index]["timestamp_local"])
        if timeframe == 1:
            inverted_available = pd.Timestamp(group.iloc[inverted_index]["timestamp_local"]) + pd.Timedelta(minutes=1)
        else:
            inverted_available = pd.Timestamp(group.iloc[inverted_index]["bucket_end_local"])
        sweep = _local(event["sweep_available_at"])
        available = _local(event["ifvg_available_at"])
        if inverted_available != available:
            raise ValueError(
                f"IFVG availability mismatch for {event['event_id']}: "
                f"{inverted_available} != {available}"
            )
        age_to_sweep = (sweep - created).total_seconds() / 60.0
        age_to_inversion = (available - created).total_seconds() / 60.0
        sweep_to_inversion = (available - sweep).total_seconds() / 60.0
        if sweep_to_inversion <= 0:
            raise ValueError(f"IFVG must become available strictly after sweep: {event['event_id']}")
        rows.append({
            **event,
            "ifvg_created_at": created.isoformat(),
            "ifvg_inversion_available_at": available.isoformat(),
            "minutes_ifvg_created_before_sweep": round(age_to_sweep, 3),
            "minutes_ifvg_created_to_inversion": round(age_to_inversion, 3),
            "minutes_sweep_to_ifvg_inversion": round(sweep_to_inversion, 3),
            "ifvg_creation_timing_bucket": _age_bucket(age_to_sweep),
            "ifvg_created_after_sweep": bool(age_to_sweep < 0),
            "ifvg_created_more_than_60m_before_sweep": bool(age_to_sweep > 60),
            "temporal_interpretation": (
                "created_after_sweep" if age_to_sweep < 0 else
                "created_before_sweep_no_source_max_age_defined"
            ),
        })
    enriched = pd.DataFrame(rows)
    sweep_keys = ['trading_date', 'window', 'level_name', 'level_price', 'sweep_available_at', 'sweep_direction']
    counts = enriched.groupby(sweep_keys, dropna=False)['candidate_timeframe_minutes'].nunique().rename('multi_timeframe_confirmation_count').reset_index()
    enriched = enriched.merge(counts, on=sweep_keys, how='left', validate='many_to_one')
    enriched['multi_timeframe_sweep_confirmed'] = enriched['multi_timeframe_confirmation_count'] > 1
    return enriched


def select_visual_review_events(enriched: pd.DataFrame) -> pd.DataFrame:
    """Review geometry-priority, old-IFVG and multi-timeframe sweep candidates."""
    geometry = enriched['visual_review_priority'] != 'standard_review'
    old_ifvg = enriched['ifvg_created_more_than_60m_before_sweep']
    multi_tf = enriched['multi_timeframe_sweep_confirmed']
    selected = enriched.loc[geometry | old_ifvg | multi_tf].copy()
    reasons = []
    for _, row in selected.iterrows():
        labels = []
        if row['visual_review_priority'] != 'standard_review':
            labels.append('geometry_priority')
        if bool(row['ifvg_created_more_than_60m_before_sweep']):
            labels.append('ifvg_over_60m_before_sweep')
        if bool(row['multi_timeframe_sweep_confirmed']):
            labels.append('multi_timeframe_sweep_confirmation')
        reasons.append(';'.join(labels))
    selected['review_reason'] = reasons
    return selected.sort_values(
        ['trading_date', 'window', 'candidate_timeframe_minutes', 'sweep_available_at']
    ).reset_index(drop=True)


def build_multitimeframe_clusters(enriched: pd.DataFrame) -> pd.DataFrame:
    """Group same sweep events across candidate IFVG timeframes; no trading gate."""
    keys = ['trading_date', 'window', 'level_name', 'level_price', 'sweep_available_at', 'sweep_direction']
    rows = []
    for key, group in enriched.groupby(keys, dropna=False, sort=True):
        timeframes = sorted(set(int(x) for x in group['candidate_timeframe_minutes']))
        targets = group[['candidate_target_name', 'candidate_target_price']].drop_duplicates()
        target_text = ';'.join(
            f"{name}:{float(price):.2f}" for name, price in targets.itertuples(index=False)
            if pd.notna(name) and pd.notna(price)
        )
        min_age = float(group['minutes_ifvg_created_before_sweep'].min())
        max_age = float(group['minutes_ifvg_created_before_sweep'].max())
        if min_age > 60:
            age_profile = 'all_ifvg_older_than_60m'
        elif max_age <= 15:
            age_profile = 'all_created_after_or_within_15m'
        elif min_age >= 0 and max_age <= 60:
            age_profile = 'all_created_within_60m'
        else:
            age_profile = 'mixed_fresh_and_old'
        rows.append({
            **dict(zip(keys, key, strict=True)),
            'timeframe_count': len(timeframes),
            'timeframes': ','.join(map(str, timeframes)),
            'ifvg_event_count': int(len(group)),
            'earliest_ifvg_available_at': group['ifvg_available_at'].min(),
            'latest_ifvg_available_at': group['ifvg_available_at'].max(),
            'min_ifvg_age_minutes_at_sweep': min_age,
            'max_ifvg_age_minutes_at_sweep': max_age,
            'ifvg_created_after_sweep_count': int(group['ifvg_created_after_sweep'].sum()),
            'ifvg_over_60m_before_sweep_count': int(group['ifvg_created_more_than_60m_before_sweep'].sum()),
            'geometry_priority_event_count': int((group['visual_review_priority'] != 'standard_review').sum()),
            'candidate_target_proxies': target_text,
            'multi_timeframe_confirmation': bool(len(timeframes) > 1),
            'multi_timeframe_age_profile': age_profile,
            'interpretation': 'descriptive_cross_timeframe_cluster_not_source_required_confirmation',
        })
    return pd.DataFrame(rows).sort_values(['trading_date', 'sweep_available_at']).reset_index(drop=True)


def _bars_for_candidate(
    event: pd.Series,
    candidate_frames: dict[int, pd.DataFrame],
    *,
    detail_1m: bool = False,
) -> list[dict[str, Any]]:
    timeframe = 1 if detail_1m else int(event["candidate_timeframe_minutes"])
    frame = candidate_frames[timeframe]
    group = frame.loc[frame["trading_date"] == str(event["trading_date"])].sort_values(
        "timestamp_local"
    ).copy()
    if detail_1m:
        sweep = _local(event["sweep_available_at"])
        inversion = _local(event["ifvg_available_at"])
        start = sweep - pd.Timedelta(minutes=15)
        end = inversion + pd.Timedelta(minutes=15)
    else:
        created = _local(event["ifvg_created_at"])
        sweep = _local(event["sweep_available_at"])
        inversion = _local(event["ifvg_available_at"])
        window_end_time = time(9, 30) if str(event["window"]) == "asia_0800_0930" else time(11, 0)
        date = pd.Timestamp(str(event["trading_date"]))
        window_end = pd.Timestamp.combine(date.date(), window_end_time).tz_localize(NY)
        start = min(created - pd.Timedelta(minutes=3 * timeframe), sweep - pd.Timedelta(minutes=15))
        end = max(window_end, inversion + pd.Timedelta(minutes=5 * timeframe))
    group = group.loc[
        (group["timestamp_local"] >= start) & (group["timestamp_local"] <= end)
    ]
    result = []
    for row in group.itertuples(index=False):
        result.append({
            "timestamp": pd.Timestamp(row.timestamp_local),
            "open": float(row.open),
            "high": float(row.high),
            "low": float(row.low),
            "close": float(row.close),
        })
    if not result:
        raise ValueError(f"No bars for chart {event['event_id']} ({timeframe}m)")
    return result


def _htf_bars_as_of(
    event: pd.Series, htf_frames: dict[int, pd.DataFrame], timeframe: int, count: int
) -> list[dict[str, Any]]:
    as_of = _local(event["ifvg_available_at"])
    frame = htf_frames[timeframe]
    group = frame.loc[
        (frame["bucket_end_local"] <= as_of)
        & frame["complete"].fillna(False).astype(bool)
    ].sort_values("bucket_end_local").tail(count)
    result = []
    for row in group.itertuples(index=False):
        if pd.Timestamp(row.bucket_end_local) > as_of:
            raise ValueError(f"Future HTF bar selected for {event['event_id']} {timeframe}m")
        result.append({
            "timestamp": pd.Timestamp(row.timestamp_local),
            "bucket_end": pd.Timestamp(row.bucket_end_local),
            "open": float(row.open),
            "high": float(row.high),
            "low": float(row.low),
            "close": float(row.close),
        })
    return result


def _daily_weekly_bars_as_of(
    event: pd.Series, daily: pd.DataFrame, daily_count: int = 12, weekly_count: int = 6
) -> dict[str, list[dict[str, Any]]]:
    """Return prior completed daily and weekly candles available at the event."""
    as_of = _local(event['ifvg_available_at'])
    event_date = str(event['trading_date'])
    current_rows = daily.loc[daily['trading_date'].astype(str) == event_date]
    if current_rows.empty:
        raise ValueError(f'Missing daily context for {event_date}')
    current_week = str(current_rows.iloc[0]['week_key'])
    frame = daily.copy()
    frame['trading_date'] = frame['trading_date'].astype(str)
    frame['timestamp_local'] = pd.to_datetime(frame['timestamp'], utc=True).dt.tz_convert(NY)
    frame['bucket_end_local'] = pd.to_datetime(frame['bucket_end'], utc=True).dt.tz_convert(NY)
    frame = frame.loc[
        frame['complete'].fillna(False).astype(bool)
        & (frame['bucket_end_local'] <= as_of)
    ].sort_values('trading_date')

    previous_daily = frame.loc[frame['trading_date'] < event_date].tail(daily_count)
    daily_bars = [{
        'timestamp': pd.Timestamp(row.timestamp_local),
        'bucket_end': pd.Timestamp(row.bucket_end_local),
        'open': float(row.open), 'high': float(row.high),
        'low': float(row.low), 'close': float(row.close),
    } for row in previous_daily.itertuples(index=False)]

    previous_weeks = frame.loc[frame['week_key'].astype(str) < current_week]
    weekly_bars = []
    for week_key, group in previous_weeks.groupby('week_key', sort=True):
        group = group.sort_values('trading_date')
        # The source sample includes 4-session holiday weeks and 5-session normal weeks.
        if len(group) < 4:
            continue
        weekly_bars.append({
            'timestamp': pd.Timestamp(group.iloc[0]['timestamp_local']),
            'bucket_end': pd.Timestamp(group.iloc[-1]['bucket_end_local']),
            'open': float(group.iloc[0]['open']),
            'high': float(group['high'].max()),
            'low': float(group['low'].min()),
            'close': float(group.iloc[-1]['close']),
            'week_key': str(week_key),
        })
    weekly_bars = weekly_bars[-weekly_count:]
    if any(bar['bucket_end'] > as_of for bar in daily_bars + weekly_bars):
        raise ValueError(f'Future daily/weekly bar selected for {event["event_id"]}')
    return {'daily': daily_bars, 'weekly': weekly_bars}


def _daily_context(event: pd.Series, daily: pd.DataFrame) -> dict[str, Any]:
    rows = daily.loc[daily["trading_date"] == str(event["trading_date"])]
    if rows.empty:
        return {}
    row = rows.iloc[0]
    fields = [
        "prev_day_open", "prev_day_high", "prev_day_low", "prev_day_close",
        "prev_day_direction", "prev_day_close_position", "prev_day_complete",
        "prev_week_open", "prev_week_high", "prev_week_low", "prev_week_close",
        "prev_week_direction", "prev_week_complete", "week_key",
    ]
    result = {}
    for field in fields:
        value = row.get(field)
        result[field] = None if pd.isna(value) else (value.item() if hasattr(value, "item") else value)
    return result


def _svg_text(x: float, y: float, text: Any, size: int = 13, fill: str = "#1f2937",
              weight: str = "normal", anchor: str = "start") -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="Segoe UI, Arial, sans-serif" '
        f'font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">'
        f'{escape(str(text))}</text>'
    )


def _draw_candle_panel(
    bars: list[dict[str, Any]], x: float, y: float, width: float, height: float,
    title: str, *, markers: list[tuple[pd.Timestamp, str, str]] | None = None,
    fvg: tuple[float, float, pd.Timestamp, pd.Timestamp] | None = None,
    levels: list[tuple[str, float, str, str]] | None = None,
    target: tuple[str, float] | None = None,
    show_time_labels: bool = True,
) -> tuple[str, dict[str, Any]]:
    """Return SVG markup and chart bounds for one OHLC panel."""
    if not bars:
        return _svg_text(x + 8, y + 24, f"{title}: no complete bars"), {}
    values = [v for b in bars for v in (b["high"], b["low"])]
    if fvg:
        values.extend([fvg[0], fvg[1]])
    if levels:
        base_min, base_max = min(values), max(values)
        base_range = max(base_max - base_min, 0.25)
        for _, price, _, _ in levels:
            if base_min - base_range * 0.20 <= price <= base_max + base_range * 0.20:
                values.append(price)
    if target:
        base_min, base_max = min(values), max(values)
        base_range = max(base_max - base_min, 0.25)
        if base_min - base_range * 0.20 <= target[1] <= base_max + base_range * 0.20:
            values.append(target[1])
    low_value, high_value = min(values), max(values)
    price_range = max(high_value - low_value, 0.25)
    low_value -= price_range * 0.10
    high_value += price_range * 0.10
    plot_x = x + 58
    plot_y = y + 35
    plot_w = width - 76
    plot_h = height - (72 if show_time_labels else 50)

    def py(price: float) -> float:
        return plot_y + (high_value - price) / (high_value - low_value) * plot_h

    def px_time(stamp: pd.Timestamp) -> float:
        first = bars[0]["timestamp"]
        last = bars[-1]["timestamp"]
        if last == first:
            return plot_x + plot_w / 2
        return plot_x + (stamp - first).total_seconds() / (last - first).total_seconds() * plot_w

    parts = [
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="{height:.1f}" rx="8" fill="#ffffff" stroke="#d1d5db"/>',
        _svg_text(x + 10, y + 22, title, 15, "#111827", "bold"),
    ]
    for i in range(5):
        price = high_value - (high_value - low_value) * i / 4
        yy = py(price)
        parts.append(f'<line x1="{plot_x:.1f}" y1="{yy:.1f}" x2="{plot_x + plot_w:.1f}" y2="{yy:.1f}" stroke="#e5e7eb"/>')
        parts.append(_svg_text(plot_x - 8, yy + 4, f"{price:.2f}", 10, "#6b7280", anchor="end"))

    if fvg:
        lower, upper, created_at, inverted_at = fvg
        left = max(plot_x, min(plot_x + plot_w, px_time(created_at)))
        right = max(plot_x, min(plot_x + plot_w, px_time(inverted_at)))
        if right <= left:
            right = min(plot_x + plot_w, left + max(2, plot_w / max(1, len(bars))))
        top = py(upper)
        bottom = py(lower)
        parts.append(
            f'<rect x="{left:.1f}" y="{top:.1f}" width="{max(2, right-left):.1f}" '
            f'height="{max(1, bottom-top):.1f}" fill="#8b5cf6" fill-opacity="0.24" stroke="#7c3aed" stroke-dasharray="5 3"/>'
        )

    if levels:
        for label, price, stroke, dash in levels:
            if low_value <= price <= high_value:
                yy = py(price)
                parts.append(
                    f'<line x1="{plot_x:.1f}" y1="{yy:.1f}" x2="{plot_x + plot_w:.1f}" y2="{yy:.1f}" '
                    f'stroke="{stroke}" stroke-width="1.2" stroke-dasharray="{dash}"/>'
                )
                parts.append(_svg_text(plot_x + plot_w - 4, yy - 4, f"{label} {price:.2f}", 10, stroke, anchor="end"))

    if target:
        label, price = target
        if low_value <= price <= high_value:
            yy = py(price)
            parts.append(f'<line x1="{plot_x:.1f}" y1="{yy:.1f}" x2="{plot_x + plot_w:.1f}" y2="{yy:.1f}" stroke="#111827" stroke-width="1.5" stroke-dasharray="2 5"/>')
            parts.append(_svg_text(plot_x + plot_w - 4, yy - 5, f"{label} {price:.2f}", 10, "#111827", anchor="end"))

    step = plot_w / max(1, len(bars))
    body_w = max(1.1, min(8.0, step * 0.64))
    for i, bar in enumerate(bars):
        cx = plot_x + (i + 0.5) * step
        color = "#16845b" if bar["close"] >= bar["open"] else "#d04b4b"
        parts.append(f'<line x1="{cx:.2f}" y1="{py(bar["high"]):.2f}" x2="{cx:.2f}" y2="{py(bar["low"]):.2f}" stroke="{color}" stroke-width="1"/>')
        top = py(max(bar["open"], bar["close"]))
        bottom = py(min(bar["open"], bar["close"]))
        parts.append(
            f'<rect x="{cx-body_w/2:.2f}" y="{top:.2f}" width="{body_w:.2f}" '
            f'height="{max(1.1, bottom-top):.2f}" fill="{color}" stroke="{color}"/>'
        )

    if markers:
        for marker_index, (stamp, label, stroke) in enumerate(markers):
            xx = px_time(stamp)
            if plot_x <= xx <= plot_x + plot_w:
                parts.append(f'<line x1="{xx:.1f}" y1="{plot_y:.1f}" x2="{xx:.1f}" y2="{plot_y + plot_h:.1f}" stroke="{stroke}" stroke-width="1.8" stroke-dasharray="6 4"/>')
                label_y = plot_y + 13 + marker_index * 13
                parts.append(_svg_text(xx + 3, label_y, label, 10, stroke, "bold"))

    if show_time_labels:
        count = min(6, len(bars))
        indexes = sorted(set(round(i * (len(bars) - 1) / max(1, count - 1)) for i in range(count)))
        for index in indexes:
            stamp = bars[index]["timestamp"]
            xx = plot_x + (index + 0.5) * step
            parts.append(_svg_text(xx, plot_y + plot_h + 18, stamp.strftime("%m-%d %H:%M"), 10, "#6b7280", anchor="middle"))
    parts.append(_svg_text(plot_x + plot_w, y + height - 8, f"{len(bars)} bars", 10, "#6b7280", anchor="end"))

    if target and not (low_value <= target[1] <= high_value):
        relation = "above" if target[1] > high_value else "below"
        parts.append(_svg_text(x + width - 10, y + 22, f"{target[0]} {target[1]:.2f} ({relation} chart scale)", 10, "#111827", anchor="end"))

    return "".join(parts), {"low": low_value, "high": high_value, "bars": len(bars)}


def htf_context_panels(event, htf_frames, daily) -> str:
    htf_panels = []
    higher_context = _daily_weekly_bars_as_of(event, daily)
    panel_specs = [
        ("Semanal", higher_context['weekly'], 45, 812, 450, 220),
        ("Diario", higher_context['daily'], 515, 812, 450, 220),
        ("4H", _htf_bars_as_of(event, htf_frames, 240, 12), 985, 812, 450, 220),
        ("1H", _htf_bars_as_of(event, htf_frames, 60, 12), 280, 1050, 450, 220),
        ("15m", _htf_bars_as_of(event, htf_frames, 15, 12), 750, 1050, 450, 220),
    ]
    for label, bars, panel_x, panel_y, panel_width, panel_height in panel_specs:
        panel, _ = _draw_candle_panel(
            bars, panel_x, panel_y, panel_width, panel_height,
            f"Contexto {label} (velas completas hasta el IFVG)",
            show_time_labels=True,
        )
        htf_panels.append(panel)
    return "".join(htf_panels)


def build_event_svg(
    event: pd.Series,
    candidate_frames: dict[int, pd.DataFrame],
    htf_frames: dict[int, pd.DataFrame],
    daily: pd.DataFrame,
) -> str:
    timeframe = int(event["candidate_timeframe_minutes"])
    candidate_bars = _bars_for_candidate(event, candidate_frames)
    detail_bars = _bars_for_candidate(event, candidate_frames, detail_1m=True)
    created = _local(event["ifvg_created_at"])
    sweep = _local(event["sweep_available_at"])
    inversion = _local(event["ifvg_available_at"])
    direction = "Direccion candidata LARGA" if int(event["sweep_direction"]) > 0 else "Direccion candidata CORTA"

    level_names = {
        "prev_day_high": "PDH", "prev_day_low": "PDL",
        "prev_week_high": "PWH", "prev_week_low": "PWL",
    }
    context = _daily_context(event, daily)
    level_rows = []
    for field, label in (
        ("prev_day_high", "PDH"), ("prev_day_low", "PDL"),
        ("prev_week_high", "PWH"), ("prev_week_low", "PWL"),
    ):
        value = context.get(field)
        if value is not None:
            level_rows.append((label, float(value), "#64748b", "4 4"))
    sweep_name = level_names.get(str(event["level_name"]), str(event["level_name"]))
    level_rows.append((f"SWEEP {sweep_name}", float(event["level_price"]), "#d97706", "7 3"))
    target = None
    if pd.notna(event.get("candidate_target_price")):
        target_name = level_names.get(str(event.get("candidate_target_name")), str(event.get("candidate_target_name")))
        target = (f"TARGET PROXY {target_name}", float(event["candidate_target_price"]))

    main_svg, main_bounds = _draw_candle_panel(
        candidate_bars, 45, 118, 1410, 390,
        f"Timeframe candidato {timeframe}m - creacion IFVG hasta el cierre de la ventana",
        markers=[
            (created, "FVG CREADO", "#7c3aed"),
            (sweep, "CIERRE DEL SWEEP", "#d97706"),
            (inversion, "IFVG CONFIRMADO", "#2563eb"),
        ],
        fvg=(float(event["fvg_lower"]), float(event["fvg_upper"]), created, inversion),
        levels=level_rows,
        target=target,
    )
    detail_svg, detail_bounds = _draw_candle_panel(
        detail_bars, 45, 535, 1410, 250,
        "Detalle 1m alrededor del sweep y la confirmacion IFVG",
        markers=[
            (sweep, "SWEEP", "#d97706"),
            (inversion, "IFVG", "#2563eb"),
        ],
        fvg=(float(event["fvg_lower"]), float(event["fvg_upper"]), created, inversion),
        levels=[(f"SWEEP {sweep_name}", float(event["level_price"]), "#d97706", "7 3")],
    )

    def fmt(name: str, value: Any) -> str:
        return f"{name}: n/a" if value is None else f"{name}: {value}"

    pd_text = (
        f"Dia anterior: PDH {context.get('prev_day_high')} | PDL {context.get('prev_day_low')} | "
        f"PDCC {context.get('prev_day_close')} | direccion {context.get('prev_day_direction')} | "
        f"posicion del cierre {context.get('prev_day_close_position')}"
    )
    pw_text = (
        f"Semana anterior: PWH {context.get('prev_week_high')} | PWL {context.get('prev_week_low')} | "
        f"cierre {context.get('prev_week_close')} | direccion {context.get('prev_week_direction')}"
    )
    age = float(event["minutes_ifvg_created_before_sweep"])
    age_label = (
        f"FVG created {abs(age):.1f} min AFTER sweep" if age < 0 else
        f"FVG created {age:.1f} min BEFORE sweep"
    )
    fvg_path = (
        f"Conteo geometrico de FVG en el camino: {event.get('fvg_path_count')} | sin tocar: "
        f"{event.get('fvg_path_count_untouched')} | not fully filled: "
        f"{event.get('fvg_path_count_not_fully_filled')}"
    )
    header = [
        _svg_text(48, 34, f"Revision visual B-2026 - {event['trading_date']} - {event['window']}", 23, "#111827", "bold"),
        _svg_text(48, 61, f"{direction} | IFVG {timeframe}m | event {event['event_id']}", 14, "#374151"),
        _svg_text(48, 85, f"Sweep {_time_text(sweep)} at {event['level_name']} {float(event['level_price']):.2f} | IFVG {_time_text(inversion)} | {age_label}", 13, "#374151"),
        _svg_text(48, 106, f"FVG zone {float(event['fvg_lower']):.2f}-{float(event['fvg_upper']):.2f} | inversion close {float(event['inversion_close']):.2f} | {target[0] + ' ' + str(target[1]) if target else 'no target proxy'}", 12, "#374151"),
    ]
    footer = [
        _svg_text(48, 1294, pd_text, 12, "#374151"),
        _svg_text(48, 1317, pw_text, 12, "#374151"),
        _svg_text(48, 1340, fvg_path, 12, "#374151"),
        _svg_text(48, 1365, "Daily Bias: SIN ANOTAR. La estructura semanal, diaria, 4H y 1H queda visible para revision manual.", 13, "#9a3412", "bold"),
        _svg_text(48, 1388, "Las velas posteriores al evento se muestran solo para inspeccion; no son evidencia previa a la entrada. Los targets son proxies, no objetivos confirmados.", 11, "#6b7280"),
        _svg_text(48, 1410, "La antiguedad IFVG es solo diagnostica. La fuente no fija una edad maxima universal; ningun candidato se descarta por esta metrica.", 11, "#6b7280"),
    ]
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="1440" viewBox="0 0 1500 1440">'
        '<rect width="1500" height="1440" fill="#f8fafc"/>'
        + "".join(header) + main_svg + detail_svg + htf_context_panels(event, htf_frames, daily) + "".join(footer)
        + "</svg>"
    )


def _candle_descriptors(bar: dict[str, Any]) -> dict[str, Any]:
    candle_range = float(bar['high']) - float(bar['low'])
    close_position = None if candle_range <= 0 else (float(bar['close']) - float(bar['low'])) / candle_range
    direction = 1 if float(bar['close']) > float(bar['open']) else (-1 if float(bar['close']) < float(bar['open']) else 0)
    return {
        'open': float(bar['open']),
        'high': float(bar['high']),
        'low': float(bar['low']),
        'close': float(bar['close']),
        'range': candle_range,
        'direction': direction,
        'close_position': close_position,
    }


def build_htf_context_matrix(
    selected: pd.DataFrame, htf_frames: dict[int, pd.DataFrame], daily: pd.DataFrame
) -> pd.DataFrame:
    """Export raw prior-day/week and last-three completed HTF candles per event.

    Candle direction and close position are descriptive OHLC fields only. They
    are not a Daily Bias classifier, market-structure swing detector, or entry.
    """
    rows = []
    for _, event in selected.iterrows():
        context = _daily_context(event, daily)
        row: dict[str, Any] = {
            'event_id': event['event_id'],
            'trading_date': event['trading_date'],
            'window': event['window'],
            'candidate_timeframe_minutes': int(event['candidate_timeframe_minutes']),
            'context_as_of_ifvg_available_at': event['ifvg_available_at'],
            'multi_timeframe_confirmation_count': event.get('multi_timeframe_confirmation_count', 1),
            'multi_timeframe_sweep_confirmed': event.get('multi_timeframe_sweep_confirmed', False),
            'review_reason': event.get('review_reason', ''),
            'prev_day_open': context.get('prev_day_open'),
            'prev_day_high': context.get('prev_day_high'),
            'prev_day_low': context.get('prev_day_low'),
            'prev_day_close': context.get('prev_day_close'),
            'prev_day_direction_ohlc_only': context.get('prev_day_direction'),
            'prev_day_close_position_ohlc_only': context.get('prev_day_close_position'),
            'prev_day_complete': context.get('prev_day_complete'),
            'prev_week_open': context.get('prev_week_open'),
            'prev_week_high': context.get('prev_week_high'),
            'prev_week_low': context.get('prev_week_low'),
            'prev_week_close': context.get('prev_week_close'),
            'prev_week_direction_ohlc_only': context.get('prev_week_direction'),
            'prev_week_complete': context.get('prev_week_complete'),
        }
        for timeframe, label in ((240, '4h'), (60, '1h'), (15, '15m')):
            bars = _htf_bars_as_of(event, htf_frames, timeframe, 3)
            row[f'{label}_completed_bars_available'] = len(bars)
            for index in range(1, 4):
                suffix = f'{label}_bar_{index}'
                if index <= len(bars):
                    bar = bars[index - 1]
                    descriptors = _candle_descriptors(bar)
                    row[f'{suffix}_start'] = bar['timestamp'].isoformat()
                    row[f'{suffix}_end'] = bar['bucket_end'].isoformat()
                    for field, value in descriptors.items():
                        row[f'{suffix}_{field}'] = value
                else:
                    for field in ('start', 'end', 'open', 'high', 'low', 'close', 'range', 'direction', 'close_position'):
                        row[f'{suffix}_{field}'] = None
            latest = bars[-1] if bars else None
            if latest:
                latest_desc = _candle_descriptors(latest)
                row[f'{label}_latest_direction_ohlc_only'] = latest_desc['direction']
                row[f'{label}_latest_close_position_ohlc_only'] = latest_desc['close_position']
            else:
                row[f'{label}_latest_direction_ohlc_only'] = None
                row[f'{label}_latest_close_position_ohlc_only'] = None
        row['daily_bias_annotation'] = ''
        row['higher_timeframe_clarity_annotation'] = ''
        row['review_notes'] = ''
        rows.append(row)
    return pd.DataFrame(rows)


def build_annotation_template(selected: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for event in selected.to_dict("records"):
        row = {
            "event_id": event["event_id"],
            "trading_date": event["trading_date"],
            "window": event["window"],
            "candidate_timeframe_minutes": event["candidate_timeframe_minutes"],
            "sweep_available_at": event["sweep_available_at"],
            "ifvg_created_at": event["ifvg_created_at"],
            "ifvg_available_at": event["ifvg_available_at"],
            "minutes_ifvg_created_before_sweep": event["minutes_ifvg_created_before_sweep"],
            "temporal_review_bucket": event["ifvg_creation_timing_bucket"],
            "visual_review_priority": event["visual_review_priority"],
            "review_reason": event.get("review_reason", ""),
            "multi_timeframe_confirmation_count": event.get("multi_timeframe_confirmation_count", 1),
            "candidate_target_name_proxy": event["candidate_target_name"],
            "candidate_target_price_proxy": event["candidate_target_price"],
        }
        row.update({field: "" for field in ANNOTATION_FIELDS})
        row.update({
            "reviewer": "",
            "source_video_timestamp": "",
            "review_notes": "",
        })
        rows.append(row)
    return pd.DataFrame(rows)


def _write_html(selected: pd.DataFrame, summary: dict[str, Any]) -> None:
    cards = []
    for event in selected.to_dict("records"):
        filename = event["event_id"].replace("|", "__").replace(":", "-") + ".svg"
        age = float(event["minutes_ifvg_created_before_sweep"])
        age_text = f"{abs(age):.0f} min despues del sweep" if age < 0 else f"{age:.0f} min antes del sweep"
        cards.append(
            f'<section class="card"><h2>{escape(event["trading_date"])} - '
            f'{escape(str(event["candidate_timeframe_minutes"]))}m - {escape(event["window"])}</h2>'
            f'<p><b>{escape(event["event_id"])}</b></p>'
            f'<p>Antiguedad IFVG al sweep: {escape(age_text)} | '
            f'Prioridad geometrica: {escape(str(event["visual_review_priority"]))}</p>'
            f'<p>Motivo de revision: {escape(str(event.get("review_reason", "")))} | '
            f'Confirmaciones IFVG multi-TF: {int(event.get("multi_timeframe_confirmation_count", 1))}</p>'
            f'<img loading="lazy" src="charts/{escape(filename)}" alt="Grafico candidato {escape(event["event_id"])}">'
            f'</section>'
        )
    html = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Revision visual Fede B-2026</title>
<style>
body{{font-family:Segoe UI,Arial,sans-serif;background:#f3f4f6;color:#111827;margin:0;padding:24px}}
header,.card{{background:white;border:1px solid #d1d5db;border-radius:12px;padding:20px;margin:0 auto 18px;max-width:1600px}}
h1{{margin-top:0}} .muted{{color:#6b7280}} .card img{{width:100%;height:auto;border:1px solid #e5e7eb}}
a{{color:#1d4ed8}} table{{border-collapse:collapse}} td,th{{padding:6px 10px;border:1px solid #e5e7eb;text-align:left}}
</style></head><body>
<header><h1>Fede B-2026 - paquete de revision visual</h1>
<p>Este paquete contiene candidatos estructurales sweep/IFVG para revision manual. No clasifica Daily Bias, valida POI, confirma objetivos ni representa operaciones.</p>
<p><b>Casos para revisar:</b> {summary["review_events"]} | <b>Pares estructurales:</b> {summary["all_structural_pairs"]} | <b>FVG creados mas de 60m antes del sweep:</b> {summary["over_60m_before_sweep"]}</p>
<p><b>Sweeps con confirmacion multi-TF:</b> {summary["multi_timeframe_sweep_groups"]} ({summary["multi_timeframe_event_pairs"]} pares en 2-3 TF)</p>
<p><b>Distribucion temporal:</b> {escape(json.dumps(summary["age_bucket_counts"], sort_keys=True))}</p>
<p><b>Perfil de los 9 clusters multi-TF:</b> 4 frescos (despues o hasta 15m antes), 1 dentro de 60m, 2 mixtos y 2 antiguos (todos >60m). Es un descriptor, no un filtro.</p>
<p><a href="fede_b2026_event_temporal_audit_41.csv">Descargar diagnostico temporal de los 41 casos</a> |
<a href="fede_b2026_visual_annotations_template.csv">Descargar plantilla de anotacion manual</a> |
<a href="fede_b2026_htf_context_matrix_25.csv">Descargar matriz HTF</a> |
<a href="fede_b2026_multitimeframe_sweep_clusters_28.csv">Descargar clusters multi-TF</a> |
<a href="fede_b2026_visual_review_notes.md">Notas de revision</a></p>
<p class="muted">Los paneles HTF usan solo velas completas cerradas antes o al momento de confirmacion IFVG. No se impone una edad maxima porque la fuente revisada no la especifica.</p></header>
{''.join(cards)}
</body></html>"""
    (OUT / "index.html").write_text(html, encoding="utf-8")


def build_visual_review_pack() -> dict[str, Any]:
    OUT.mkdir(parents=True, exist_ok=True)
    charts_dir = OUT / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)
    events = pd.read_parquet(EVENTS)
    _, candidate_frames, htf_frames, daily = load_source_frames()
    enriched = enrich_event_timing(events, candidate_frames)
    selected = select_visual_review_events(enriched)

    timing_csv = OUT / "fede_b2026_event_temporal_audit_41.csv"
    enriched.to_csv(timing_csv, index=False)
    annotations = build_annotation_template(selected)
    annotation_path = OUT / "fede_b2026_visual_annotations_template.csv"
    annotations.to_csv(annotation_path, index=False)
    context_matrix = build_htf_context_matrix(selected, htf_frames, daily)
    context_matrix_path = OUT / "fede_b2026_htf_context_matrix_25.csv"
    context_matrix.to_csv(context_matrix_path, index=False)
    (OUT / "fede_b2026_htf_context_matrix_12.csv").unlink(missing_ok=True)
    clusters = build_multitimeframe_clusters(enriched)
    cluster_path = OUT / "fede_b2026_multitimeframe_sweep_clusters_28.csv"
    clusters.to_csv(cluster_path, index=False)

    chart_files = []
    for _, event in selected.iterrows():
        filename = str(event["event_id"]).replace("|", "__").replace(":", "-") + ".svg"
        svg = build_event_svg(event, candidate_frames, htf_frames, daily)
        (charts_dir / filename).write_text(svg, encoding="utf-8")
        chart_files.append(str(Path("charts") / filename))

    age_counts = {
        str(k): int(v) for k, v in enriched["ifvg_creation_timing_bucket"].value_counts().sort_index().items()
    }
    summary = {
        "status": "visual_review_pack_only_no_signal_or_backtest",
        "all_structural_pairs": int(len(enriched)),
        "unique_dates": int(enriched["trading_date"].nunique()),
        "review_events": int(len(selected)),
        "unique_sweep_groups": int(len(clusters)),
        "multi_timeframe_sweep_groups": int(clusters["multi_timeframe_confirmation"].sum()),
        "multi_timeframe_event_pairs": int(clusters.loc[clusters["multi_timeframe_confirmation"], "ifvg_event_count"].sum()),
        "multi_timeframe_group_distribution": {str(k): int(v) for k, v in clusters.loc[clusters["multi_timeframe_confirmation"], "timeframe_count"].value_counts().sort_index().items()},
        "multi_timeframe_age_profile_counts": {str(k): int(v) for k, v in clusters.loc[clusters["multi_timeframe_confirmation"], "multi_timeframe_age_profile"].value_counts().sort_index().items()},
        "over_60m_before_sweep": int(enriched["ifvg_created_more_than_60m_before_sweep"].sum()),
        "created_after_sweep": int(enriched["ifvg_created_after_sweep"].sum()),
        "age_bucket_counts": age_counts,
        "review_selection_rule": "all geometry-priority candidates, all candidates whose IFVG was created more than 60 minutes before the sweep, and every candidate belonging to a sweep confirmed in multiple IFVG timeframes; review priority only, not a source-required entry rule",
        "daily_bias_annotations": 0,
        "automated_trade_signals": 0,
        "htf_future_bars_selected": 0,
        "topdown_context_panels": ["weekly", "daily", "4h", "1h", "15m"],
        "chart_files": chart_files,
        "timing_csv": str(timing_csv.relative_to(ROOT)),
        "annotation_template": str(annotation_path.relative_to(ROOT)),
        "htf_context_matrix": str(context_matrix_path.relative_to(ROOT)),
        "multitimeframe_clusters": str(cluster_path.relative_to(ROOT)),
        "limitations": [
            "A sweep/IFVG pair is a structural candidate, not a validated Fede setup.",
            "Daily Bias, day quality, POI relevance, visual FVG clarity and model classification remain manual.",
            "Prior-day/prior-week levels are candidate target proxies, not a complete liquidity map.",
            "No source-defined universal maximum age exists in the reviewed strategy material; old IFVGs are flagged, not rejected.",
            "Charts show post-event price bars for inspection; these must not be used as pre-entry evidence.",
            "No entry, stop, target execution, costs, P&L, broker or live order is simulated.",
        ],
    }
    (OUT / "fede_b2026_visual_review_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    notes = [
        "# Fede B-2026 - paquete de revision visual",
        "",
        "Estado: material de revision solamente. Sin senales ni backtest.",
        "",
        f"- Pares estructurales sweep/IFVG: {len(enriched)}",
        f"- Fechas de negociacion: {enriched['trading_date'].nunique()}",
        f"- Casos seleccionados para revision: {len(selected)}",
        f"- Sweeps con confirmacion multi-TF: {int(clusters['multi_timeframe_confirmation'].sum())} ({int(clusters.loc[clusters['multi_timeframe_confirmation'], 'ifvg_event_count'].sum())} pares)",
        f"- IFVG creados mas de 60 minutos antes del sweep: {int(enriched['ifvg_created_more_than_60m_before_sweep'].sum())}",
        f"- IFVG creados despues del sweep: {int(enriched['ifvg_created_after_sweep'].sum())}",
        "",
        "## Antiguedad de creacion del IFVG",
        "",
        "| Categoria temporal | Casos |",
        "|---|---:|",
    ]
    for key, value in age_counts.items():
        notes.append(f"| {key} | {value} |")
    notes.extend([
        "",
        "Estas categorias son diagnosticas, no reglas de la estrategia. La fuente revisada no define una edad maxima universal para IFVG; por eso las zonas antiguas no se descartan automaticamente.",
        "",
        "## Seleccion de casos",
        "",
        "Se incluyen todos los candidatos con prioridad geometrica de FVG en el camino, todos los IFVG creados mas de 60 minutos antes del sweep y todos los pares de los sweeps confirmados en mas de un timeframe. La confluencia multi-TF es un criterio de revision, no una regla de entrada de Fede.",
        "",
        "## Revision manual requerida",
        "",
        "1. Leer estructura semanal, diaria, 4H y 1H; anotar Daily Bias y si el contexto HTF es claro.",
        "2. Confirmar si el nivel barrido es liquidez externa relevante y no solo un proxy del dia/semana anterior.",
        "3. Identificar el POI real y comprobar si la reaccion coincide con la fuente.",
        "4. Inspeccionar el IFVG en su timeframe y verificar inversion por cierre del cuerpo, no solo por mecha.",
        "5. Determinar si hay un solo FVG visualmente claro en el camino al objetivo de liquidez confirmado; el conteo geometrico no lo sustituye.",
        "6. Clasificar manipulacion, continuacion o retroceso solo despues de revisar explicitamente las oportunidades anteriores.",
        "7. Registrar el timestamp exacto del video fuente o la evidencia grafica y las notas en el CSV de anotaciones.",
        "",
        "## Archivos",
        "",
        "- index.html: galeria visual de graficos.",
        "- charts/: graficos SVG de cada candidato seleccionado.",
        "- fede_b2026_event_temporal_audit_41.csv: timestamps de creacion, sweep e inversion de los 41 pares.",
        "- fede_b2026_visual_annotations_template.csv: plantilla vacia para etiquetas manuales.",
        "- fede_b2026_htf_context_matrix_25.csv: OHLC de las ultimas tres velas 4H/1H/15m completas disponibles al IFVG; descriptores, no clasificacion de bias. Los graficos agregan seis semanas y doce sesiones diarias previas completas.",
        "- fede_b2026_multitimeframe_sweep_clusters_28.csv: 28 sweeps unicos agrupados por las temporalidades IFVG que los corroboran; descriptivo, no requisito de estrategia.",
        "- No se producen estadisticas de operaciones ni afirmaciones de rendimiento.",
    ])
    multi_groups = clusters.loc[clusters['multi_timeframe_confirmation']]
    multi_table_at = notes.index("## Revision manual requerida")
    multi_table = [
        "## Perfil temporal de los sweeps multi-TF",
        "",
        "| Fecha | TF | Edad IFVG min-max (min) | Perfil temporal |",
        "|---|---|---:|---|",
    ]
    for _, group in multi_groups.iterrows():
        multi_table.append(
            f"| {group['trading_date']} | {group['timeframes']} | "
            f"{float(group['min_ifvg_age_minutes_at_sweep']):.0f} to {float(group['max_ifvg_age_minutes_at_sweep']):.0f} | "
            f"{group['multi_timeframe_age_profile']} |"
        )
    multi_table.append("")
    notes[multi_table_at:multi_table_at] = multi_table
    table_at = notes.index("## Revision manual requerida")
    case_table = [
        "## Casos seleccionados para revision",
        "",
        "| Fecha | TF | Sweep ET | IFVG ET | Antiguedad al sweep (min) | Confirmaciones TF | Motivo |",
        "|---|---:|---|---|---:|---:|---|",
    ]
    for _, event in selected.iterrows():
        case_table.append(
            f"| {event['trading_date']} | {int(event['candidate_timeframe_minutes'])}m | "
            f"{_local(event['sweep_available_at']).strftime('%H:%M')} | "
            f"{_local(event['ifvg_available_at']).strftime('%H:%M')} | "
            f"{float(event['minutes_ifvg_created_before_sweep']):.0f} | "
            f"{int(event['multi_timeframe_confirmation_count'])} | "
            f"{event['review_reason']} |"
        )
    case_table.append("")
    notes[table_at:table_at] = case_table
    notes_path = OUT / "fede_b2026_visual_review_notes.md"
    notes_path.write_text("\n".join(notes) + "\n", encoding="utf-8")
    _write_html(selected, summary)
    return summary


def main() -> None:
    print(json.dumps(build_visual_review_pack(), indent=2))


if __name__ == "__main__":
    main()
