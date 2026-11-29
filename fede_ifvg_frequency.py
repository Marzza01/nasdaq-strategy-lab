"""Raw IFVG frequency audit on MNQ; counts structures, never trades or P&L."""
from __future__ import annotations
from collections import defaultdict
from datetime import time
import json
from pathlib import Path
import pandas as pd
from fede_2026_ifvg import detect_fvgs, detect_ifvg_events
from fede_full_session_data import DATA, ROOT, load_symbol

DERIVED = ROOT / 'data' / 'derived' / 'fede_full_session'
OUT = ROOT / 'reports' / 'fede_ifvg_frequency_132.json'
WINDOWS = {'asia_0800_0930': (time(8, 0), time(9, 30)), 'ny_am_0930_1100': (time(9, 30), time(11, 0))}


def _bars(frame: pd.DataFrame, timestamp_col: str) -> list[dict]:
    rows = []
    for row in frame.sort_values(timestamp_col).itertuples(index=False):
        ts = getattr(row, timestamp_col)
        if not isinstance(ts, pd.Timestamp):
            ts = pd.Timestamp(ts)
        if ts.tzinfo is None:
            raise ValueError('all timestamps must be timezone-aware')
        rows.append({'timestamp': ts.to_pydatetime(), 'o': float(row.open), 'h': float(row.high),
                     'l': float(row.low), 'c': float(row.close)})
    return rows


def _window(ts) -> str | None:
    local = ts.time().replace(tzinfo=None)
    for name, (start, end) in WINDOWS.items():
        if start <= local < end:
            return name
    return None


def audit_timeframe(frame: pd.DataFrame, timeframe: int, timestamp_col: str, sessions: list[str]) -> dict:
    totals = {'sessions': len(sessions), 'bars': 0, 'fvg_created': 0, 'ifvg_inversions': 0,
              'sessions_with_fvg': 0, 'sessions_with_ifvg': 0, 'by_window': {name: {
                  'fvg_created': 0, 'ifvg_inversions': 0, 'sessions_with_ifvg': 0
              } for name in WINDOWS}}
    grouped = {str(day): group for day, group in frame.groupby('trading_date', sort=False)}
    for day in sessions:
        group = grouped.get(day)
        if group is None:
            continue
        rows = _bars(group, timestamp_col)
        fvgs = detect_fvgs(rows, timeframe_minutes=timeframe)
        events = detect_ifvg_events(rows, timeframe_minutes=timeframe)
        totals['bars'] += len(rows)
        totals['fvg_created'] += len(fvgs)
        totals['ifvg_inversions'] += len(events)
        totals['sessions_with_fvg'] += bool(fvgs)
        totals['sessions_with_ifvg'] += bool(events)
        for name in WINDOWS:
            start, end = WINDOWS[name]
            window_fvgs = [f for f in fvgs if start <= rows[f.created_index]['timestamp'].time().replace(tzinfo=None) < end]
            window_events = [e for e in events if start <= rows[e.inverted_index]['timestamp'].time().replace(tzinfo=None) < end]
            totals['by_window'][name]['fvg_created'] += len(window_fvgs)
            totals['by_window'][name]['ifvg_inversions'] += len(window_events)
            totals['by_window'][name]['sessions_with_ifvg'] += bool(window_events)
    totals['mean_fvg_per_session'] = round(totals['fvg_created'] / len(sessions), 2)
    totals['mean_ifvg_per_session'] = round(totals['ifvg_inversions'] / len(sessions), 2)
    totals['inversion_per_fvg_pct'] = round(totals['ifvg_inversions'] / totals['fvg_created'] * 100, 2) if totals['fvg_created'] else None
    for name in WINDOWS:
        n = totals['by_window'][name]['ifvg_inversions']
        totals['by_window'][name]['mean_ifvg_per_session'] = round(n / len(sessions), 2)
    return totals


def main():
    raw, _ = load_symbol('MNQ')
    raw['timestamp'] = raw['timestamp_local']
    dates = sorted(raw['trading_date'].astype(str).unique())
    results = {'1m': audit_timeframe(raw, 1, 'timestamp', dates)}
    for timeframe in (5, 15):
        frame = pd.read_parquet(DERIVED / f'MNQ_{timeframe}m.parquet')
        frame = frame.loc[frame['complete'].astype(bool)].copy()
        frame['timestamp'] = pd.to_datetime(frame['timestamp'], utc=True).dt.tz_convert('America/New_York')
        results[f'{timeframe}m'] = audit_timeframe(frame, timeframe, 'timestamp', dates)
    report = {
        'status': 'raw_structure_frequency_only_not_strategy_backtest',
        'instrument': 'MNQ', 'sessions': len(dates), 'date_range': [dates[0], dates[-1]],
        'windows_et': {k: [v[0].isoformat(), v[1].isoformat()] for k, v in WINDOWS.items()},
        'results': results,
        'limitations': [
            'Counts three-candle OHLC gaps and the first strict close-through inversion only.',
            'No liquidity sweep, Daily Bias, target path, single-clear-FVG visual check, stop, target, fill, cost or trade is modeled.',
            'This measures raw structure availability and cannot be interpreted as win rate, expectancy, profitability or signal frequency.',
            'Only complete 5m/15m bars are considered; continuity checks prevent gaps across missing buckets.'
        ]
    }
    OUT.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
