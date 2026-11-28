"""Causal, source-traceable context features for Fede's 2026 strategy.
This module builds inputs and session labels; it does not generate trade signals.
"""
from __future__ import annotations
from datetime import date, datetime, time
import json
from pathlib import Path
import pandas as pd
from zoneinfo import ZoneInfo
from fede_full_session_data import DATA, ROOT, load_symbol

NY = ZoneInfo('America/New_York')
DERIVED = ROOT / 'data' / 'derived' / 'fede_full_session'
OUT = ROOT / 'reports' / 'fede_context_features_2026.json'
WINDOWS = {
    'asia_0800_0930': (8 * 60, 9 * 60 + 30),
    'ny_am_0930_1100': (9 * 60 + 30, 11 * 60),
}


def session_window_name(local_minute: int) -> str | None:
    for name, (start, end) in WINDOWS.items():
        if start <= local_minute < end:
            return name
    return None


def _week_key(value) -> str:
    d = pd.Timestamp(value).date()
    iso = d.isocalendar()
    return f'{iso.year}-W{iso.week:02d}'


def build_daily_context(daily: pd.DataFrame) -> pd.DataFrame:
    """Attach prior completed session and prior completed ISO-week levels only."""
    required = {'trading_date', 'open', 'high', 'low', 'close', 'volume', 'complete'}
    if not required.issubset(daily.columns):
        raise ValueError(f'missing daily fields: {required - set(daily.columns)}')
    out = daily.sort_values('trading_date').copy().reset_index(drop=True)
    out['week_key'] = out['trading_date'].map(_week_key)
    base = ['open', 'high', 'low', 'close', 'volume', 'complete']
    for col in base:
        out[f'prev_day_{col}'] = out[col].shift(1)
    out['prev_day_range'] = out['prev_day_high'] - out['prev_day_low']
    out['prev_day_close_position'] = (
        (out['prev_day_close'] - out['prev_day_low']) / out['prev_day_range'].replace(0, pd.NA)
    )
    out['prev_day_direction'] = (out['prev_day_close'] > out['prev_day_open']).astype('Int64') - (
        out['prev_day_close'] < out['prev_day_open']).astype('Int64')
    weekly = out.groupby('week_key', sort=True).agg(
        week_open=('open', 'first'), week_high=('high', 'max'),
        week_low=('low', 'min'), week_close=('close', 'last'),
        week_volume=('volume', 'sum'), week_complete=('complete', 'all'),
        week_sessions=('trading_date', 'count'),
    ).reset_index()
    weekly = weekly.sort_values('week_key').reset_index(drop=True)
    for col in ('week_open', 'week_high', 'week_low', 'week_close', 'week_volume', 'week_complete', 'week_sessions'):
        weekly[f'prev_{col}'] = weekly[col].shift(1)
    prev_week_cols = ['week_key'] + [f'prev_{x}' for x in (
        'week_open', 'week_high', 'week_low', 'week_close', 'week_volume', 'week_complete', 'week_sessions')]
    out = out.merge(weekly[prev_week_cols], on='week_key', how='left', validate='many_to_one')
    out['prev_week_direction'] = (out['prev_week_close'] > out['prev_week_open']).astype('Int64') - (
        out['prev_week_close'] < out['prev_week_open']).astype('Int64')
    out['context_is_input_only'] = True
    return out


def _latest_complete_asof(frame: pd.DataFrame, cutoff: pd.Timestamp) -> pd.Series | None:
    if frame.empty:
        return None
    ends = pd.to_datetime(frame['bucket_end'], utc=True).dt.tz_convert(NY)
    eligible = frame.loc[(ends <= cutoff) & frame['complete'].astype(bool)].copy()
    if eligible.empty:
        return None
    eligible['_end'] = ends.loc[eligible.index]
    return eligible.sort_values('_end').iloc[-1]


def build_htf_snapshots(
    daily_context: pd.DataFrame,
    frames: dict[int, pd.DataFrame],
    windows: dict[str, tuple[int, int]] = WINDOWS,
) -> pd.DataFrame:
    """Snapshot last completed 4h/1h/15m bars at each strategy window open."""
    records = []
    by_tf_day = {}
    for tf, frame in frames.items():
        copy = frame.copy()
        copy['trading_date'] = copy['trading_date'].astype(str)
        for day, group in copy.groupby('trading_date', sort=False):
            by_tf_day[(tf, day)] = group
    for row in daily_context.itertuples(index=False):
        day = str(row.trading_date)
        for window_name, (start_minute, _) in windows.items():
            cutoff = pd.Timestamp(datetime.combine(
                date.fromisoformat(day), time(start_minute // 60, start_minute % 60), tzinfo=NY
            ))
            rec = {
                'trading_date': day,
                'window': window_name,
                'context_available_at': cutoff.isoformat(),
                'prev_day_high': getattr(row, 'prev_day_high'),
                'prev_day_low': getattr(row, 'prev_day_low'),
                'prev_day_close': getattr(row, 'prev_day_close'),
                'prev_day_complete': getattr(row, 'prev_day_complete'),
                'prev_week_high': getattr(row, 'prev_week_high'),
                'prev_week_low': getattr(row, 'prev_week_low'),
                'prev_week_close': getattr(row, 'prev_week_close'),
                'prev_week_complete': getattr(row, 'prev_week_complete'),
            }
            for tf in sorted(frames):
                candidate = _latest_complete_asof(by_tf_day.get((tf, day), pd.DataFrame()), cutoff)
                prefix = f'last_{tf}m'
                if candidate is None:
                    for col in ('timestamp', 'bucket_end', 'open', 'high', 'low', 'close', 'volume'):
                        rec[f'{prefix}_{col}'] = None
                else:
                    for col in ('timestamp', 'bucket_end', 'open', 'high', 'low', 'close', 'volume'):
                        rec[f'{prefix}_{col}'] = candidate[col]
            records.append(rec)
    return pd.DataFrame(records)


def build_window_bars(mnq: pd.DataFrame) -> pd.DataFrame:
    """Label only the two 2026 trade windows; bars retain their actual timestamps."""
    out = mnq.copy()
    local_minute = out['timestamp_local'].dt.hour * 60 + out['timestamp_local'].dt.minute
    out['window'] = local_minute.map(session_window_name)
    out = out[out['window'].notna()].copy()
    out['window_start_minute'] = out['window'].map({k: v[0] for k, v in WINDOWS.items()})
    out['minute_from_window_open'] = local_minute.loc[out.index] - out['window_start_minute']
    return out[['trading_date', 'timestamp_utc', 'timestamp_local', 'window',
                'minute_from_window_open', 'open', 'high', 'low', 'close', 'volume']].reset_index(drop=True)


def build_nq_es_common(nq: pd.DataFrame, es: pd.DataFrame) -> pd.DataFrame:
    """Inner-join correlated instruments; never forward-fill missing timestamps."""
    cols = ['timestamp_utc', 'trading_date', 'open', 'high', 'low', 'close', 'volume']
    n = nq[cols].rename(columns={c: f'nq_{c}' for c in cols if c not in ('timestamp_utc', 'trading_date')})
    e = es[cols].rename(columns={c: f'es_{c}' for c in cols if c not in ('timestamp_utc', 'trading_date')})
    merged = n.merge(e, on='timestamp_utc', how='inner', suffixes=('', '_es_date'), validate='one_to_one')
    if 'trading_date_es_date' in merged and not (merged['trading_date'] == merged['trading_date_es_date']).all():
        raise ValueError('ES/NQ trading dates differ at shared timestamps')
    if 'trading_date_es_date' in merged:
        merged = merged.drop(columns='trading_date_es_date')
    return merged.sort_values('timestamp_utc').reset_index(drop=True)


def main():
    daily = pd.read_parquet(DERIVED / 'MNQ_1380m.parquet')
    daily_context = build_daily_context(daily)
    tf_frames = {tf: pd.read_parquet(DERIVED / f'MNQ_{tf}m.parquet') for tf in (15, 60, 240)}
    snapshots = build_htf_snapshots(daily_context, tf_frames)
    mnq, mnq_summary = load_symbol('MNQ')
    nq, nq_summary = load_symbol('NQ')
    es, es_summary = load_symbol('ES')
    windows = build_window_bars(mnq)
    nq_es = build_nq_es_common(nq, es)
    daily_path = DERIVED / 'MNQ_daily_context.parquet'
    snapshots_path = DERIVED / 'MNQ_htf_snapshots.parquet'
    windows_path = DERIVED / 'MNQ_2026_window_bars.parquet'
    smt_path = DERIVED / 'NQ_ES_1m_common.parquet'
    daily_context.to_parquet(daily_path, index=False)
    snapshots.to_parquet(snapshots_path, index=False)
    windows.to_parquet(windows_path, index=False)
    nq_es.to_parquet(smt_path, index=False)
    report = {
        'status': 'context_inputs_built_no_trade_signals',
        'daily_context_rows': len(daily_context),
        'daily_context_first_date': str(daily_context.iloc[0]['trading_date']),
        'daily_context_last_date': str(daily_context.iloc[-1]['trading_date']),
        'previous_day_context_available': int(daily_context['prev_day_close'].notna().sum()),
        'previous_week_context_available': int(daily_context['prev_week_close'].notna().sum()),
        'htf_snapshot_rows': len(snapshots),
        'window_bar_rows': len(windows),
        'window_counts': windows['window'].value_counts().to_dict(),
        'nq_es_common_rows': len(nq_es),
        'nq_es_alignment': 'inner join only; no forward-fill or interpolation',
        'outputs': [str(x.relative_to(ROOT)) for x in (daily_path, snapshots_path, windows_path, smt_path)],
        'rules_not_implemented': [
            'Daily Bias classification; inputs are exposed, no direction label invented',
            'swing/pivot identification and protected high/low',
            'SMT direction mapping between which index swept the pivot',
            'CISD anchor selection from last opposing candle/series',
            'single-clear-FVG-on-path and the complete third 2026 setup variable',
        ],
    }
    OUT.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
