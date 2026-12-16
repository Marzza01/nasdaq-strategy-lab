"""Causal event log for prior-day/prior-week liquidity levels.

This is a structural audit, not a complete Fede sweep detector or trade signal.
A close back inside is logged as a reclaim candidate, not imposed as a universal rule.
"""
from __future__ import annotations
from datetime import time
import json
from pathlib import Path
import pandas as pd
from fede_full_session_data import load_symbol, ROOT

DERIVED = ROOT / 'data' / 'derived' / 'fede_full_session'
OUT = ROOT / 'reports' / 'fede_liquidity_level_events_132.json'
WINDOWS = {
    'asia_0800_0930': (time(8, 0), time(9, 30)),
    'ny_am_0930_1100': (time(9, 30), time(11, 0)),
}
LEVELS = {
    'prev_day_high': 'high',
    'prev_day_low': 'low',
    'prev_week_high': 'high',
    'prev_week_low': 'low',
}


def _window(timestamp) -> str:
    local_time = timestamp.time().replace(tzinfo=None)
    for name, (start, end) in WINDOWS.items():
        if start <= local_time < end:
            return name
    return 'outside_strategy_windows'


def scan_level_events(bars: pd.DataFrame, level_name: str, level_price: float) -> list[dict]:
    """Log touch, penetration, close-outside and first close-back-inside events."""
    if level_name not in LEVELS:
        raise ValueError(f'unsupported level: {level_name}')
    if bars.empty:
        return []
    side = LEVELS[level_name]
    if level_price is None or pd.isna(level_price):
        return []
    level = float(level_price)
    ordered = bars.sort_values('timestamp_local').reset_index(drop=True)
    if ordered['timestamp_local'].duplicated().any():
        raise ValueError('duplicate bar starts in liquidity scan')
    events = []
    touched = False
    penetrated = False
    reclaimed = False
    first_penetration_index = None
    max_excursion = 0.0
    previous_close = None
    first_breakout_close = False

    def emit(kind: str, i: int, row, **extra):
        available_at = row.timestamp_local + pd.Timedelta(minutes=1)
        events.append({
            'trading_date': str(row.trading_date),
            'bar_start_et': row.timestamp_local.isoformat(),
            'available_at_et': available_at.isoformat(),
            'window': _window(available_at),
            'level_name': level_name,
            'level_side': side,
            'level_price': level,
            'event_type': kind,
            'bar_index': i,
            'open': float(row.open), 'high': float(row.high),
            'low': float(row.low), 'close': float(row.close),
            **extra,
        })

    for i, row in enumerate(ordered.itertuples(index=False)):
        o, h, l, c = map(float, (row.open, row.high, row.low, row.close))
        if side == 'high':
            intersects = l <= level <= h
            approached_from_inside = (o <= level) or (previous_close is not None and previous_close <= level)
            penetrates_now = intersects and h > level and approached_from_inside
            excursion = max(0.0, h - level)
            close_back_inside = c < level
            close_outside = c > level
        else:
            intersects = l <= level <= h
            approached_from_inside = (o >= level) or (previous_close is not None and previous_close >= level)
            penetrates_now = intersects and l < level and approached_from_inside
            excursion = max(0.0, level - l)
            close_back_inside = c > level
            close_outside = c < level

        if intersects and not touched:
            emit('touch', i, row, close_offset_points=round(c - level, 4))
            touched = True
        if penetrates_now and not penetrated:
            penetrated = True
            first_penetration_index = i
            max_excursion = excursion
            emit('penetration', i, row, excursion_points=round(excursion, 4))
        elif penetrated:
            max_excursion = max(max_excursion, excursion)

        if penetrated and close_outside and not first_breakout_close:
            emit('close_outside_level', i, row,
                 close_offset_points=round(c - level, 4),
                 bars_since_penetration=i - first_penetration_index)
            first_breakout_close = True
        if penetrated and close_back_inside and not reclaimed:
            emit('reclaim_candidate', i, row,
                 close_offset_points=round(c - level, 4),
                 bars_since_penetration=i - first_penetration_index,
                 max_excursion_points=round(max_excursion, 4),
                 same_bar_as_penetration=(i == first_penetration_index))
            reclaimed = True
        previous_close = c
    return events


def build_event_log(mnq: pd.DataFrame, daily_context: pd.DataFrame) -> pd.DataFrame:
    mnq = mnq.copy()
    mnq['trading_date'] = mnq['trading_date'].astype(str)
    context = daily_context.copy()
    context['trading_date'] = context['trading_date'].astype(str)
    grouped = {day: group for day, group in mnq.groupby('trading_date', sort=False)}
    rows = []
    for context_row in context.itertuples(index=False):
        day = str(context_row.trading_date)
        bars = grouped.get(day)
        if bars is None:
            continue
        for level_name in LEVELS:
            level_price = getattr(context_row, level_name, None)
            if level_price is None or pd.isna(level_price):
                continue
            level_snapshot = {
                key: (float(getattr(context_row, key)) if pd.notna(getattr(context_row, key)) else None)
                for key in LEVELS
            }
            for event in scan_level_events(bars, level_name, float(level_price)):
                event.update(level_snapshot)
                rows.append(event)
    return pd.DataFrame(rows)


def main() -> None:
    mnq, mnq_summary = load_symbol('MNQ')
    daily = pd.read_parquet(DERIVED / 'MNQ_daily_context.parquet')
    events = build_event_log(mnq, daily)
    if not events.empty:
        events = events.sort_values(['available_at_et', 'trading_date', 'level_name', 'event_type']).reset_index(drop=True)
    event_counts = events.groupby(['level_name', 'event_type']).size().to_dict() if not events.empty else {}
    window_counts = events.groupby(['window', 'event_type']).size().to_dict() if not events.empty else {}
    session_reclaims = (
        events.loc[events['event_type'] == 'reclaim_candidate', ['trading_date', 'level_name']]
        .drop_duplicates().groupby('level_name').size().to_dict()
        if not events.empty else {}
    )
    output = DERIVED / 'MNQ_liquidity_level_events.parquet'
    events.to_parquet(output, index=False)
    report = {
        'status': 'prior_day_week_level_event_audit_not_trade_signals',
        'instrument': 'MNQ',
        'sessions': mnq_summary['trading_sessions'],
        'date_range': mnq_summary['date_range'],
        'levels': list(LEVELS),
        'events_total': int(len(events)),
        'event_counts': {f'{k[0]}|{k[1]}': int(v) for k, v in event_counts.items()},
        'window_counts': {f'{k[0]}|{k[1]}': int(v) for k, v in window_counts.items()},
        'sessions_with_reclaim_candidate_by_level': {k: int(v) for k, v in session_reclaims.items()},
        'output': str(output.relative_to(ROOT)),
        'limitations': [
            'PDH/PDL and prior-week high/low are candidate reference levels, not a complete external-liquidity/swing map.',
            'A reclaim after penetration is logged as a candidate event only; Fede may use other sweep/reversal definitions.',
            'No inducement, protected swing, SMT direction, HTF Daily Bias, target selection, IFVG sequence, CISD, stop, fill, cost or P&L is applied.',
            'A 1-minute OHLC bar does not expose the exact intrabar event sequence; timestamps refer to bar start.',
            'No event count should be interpreted as a trade count or evidence of profitability.'
        ],
    }
    OUT.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
