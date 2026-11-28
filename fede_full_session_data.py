"""Audit and aggregate full CME equity-index sessions from UTC 1-minute CSV bars.
No missing prices are interpolated or forward-filled.
"""
from __future__ import annotations
from collections import Counter
from datetime import date, datetime, time, timedelta
import json
from pathlib import Path
from zoneinfo import ZoneInfo
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data' / 'multialphas_sample'
OUT = ROOT / 'reports' / 'fede_full_session_audit_132.json'
NY = ZoneInfo('America/New_York')
SESSION_OPEN = time(18, 0)
MAINTENANCE_START = time(17, 0)
FULL_SESSION_MINUTES = 1380
OBSERVED_SHORT_MINUTES = 1140
TIMEFRAMES = (1, 5, 15, 60, 240, 1380)


def trading_date_for(timestamp: datetime) -> date | None:
    if timestamp.tzinfo is None:
        raise ValueError('timestamp must be timezone-aware')
    local = timestamp.astimezone(NY)
    local_time = local.timetz().replace(tzinfo=None)
    if local_time >= SESSION_OPEN:
        return local.date() + timedelta(days=1)
    if local_time < MAINTENANCE_START:
        return local.date()
    return None


def session_open_for(trading_date: date) -> datetime:
    return datetime.combine(trading_date - timedelta(days=1), SESSION_OPEN, tzinfo=NY)


def session_offset(timestamp: datetime, trading_date: date) -> int:
    local = timestamp.astimezone(NY)
    return int((local - session_open_for(trading_date)).total_seconds() // 60)


def expected_session_minutes(symbol_counts: list[int]) -> int:
    """Infer only the two observed sample lengths from the cross-symbol median."""
    if not symbol_counts:
        raise ValueError('symbol_counts cannot be empty')
    ordered = sorted(int(x) for x in symbol_counts)
    median = ordered[len(ordered) // 2]
    return OBSERVED_SHORT_MINUTES if median <= OBSERVED_SHORT_MINUTES else FULL_SESSION_MINUTES


def aggregate_session(bars: list[dict], timeframe_minutes: int, expected_session_minutes: int) -> list[dict]:
    if timeframe_minutes <= 0 or expected_session_minutes <= 0:
        raise ValueError('timeframe and expected session length must be positive')
    groups: dict[int, list[dict]] = {}
    trading_date = bars[0]['trading_date'] if bars else None
    if trading_date is None:
        return []
    for bar in bars:
        offset = session_offset(bar['timestamp'], trading_date)
        if offset < 0 or offset >= expected_session_minutes:
            continue
        groups.setdefault(offset // timeframe_minutes, []).append(bar)
    result = []
    bucket_count = (expected_session_minutes + timeframe_minutes - 1) // timeframe_minutes
    for bucket in range(bucket_count):
        rows = sorted(groups.get(bucket, []), key=lambda x: x['timestamp'])
        start_offset = bucket * timeframe_minutes
        expected = min(timeframe_minutes, expected_session_minutes - start_offset)
        if not rows:
            result.append({'bucket': bucket, 'bar_count': 0, 'expected_bar_count': expected, 'complete': False})
            continue
        bucket_start = session_open_for(trading_date) + timedelta(minutes=start_offset)
        bucket_end = bucket_start + timedelta(minutes=expected)
        result.append({
            'trading_date': trading_date.isoformat(),
            'timeframe_minutes': timeframe_minutes,
            'bucket': bucket,
            'timestamp': bucket_start.isoformat(),
            'bucket_end': bucket_end.isoformat(),
            'actual_first_timestamp': rows[0]['timestamp'].isoformat() if rows else None,
            'actual_last_timestamp': rows[-1]['timestamp'].isoformat() if rows else None,
            'open': float(rows[0]['open']) if rows else None,
            'high': max(float(x['high']) for x in rows) if rows else None,
            'low': min(float(x['low']) for x in rows) if rows else None,
            'close': float(rows[-1]['close']) if rows else None,
            'volume': int(sum(int(x['volume']) for x in rows)) if rows else None,
            'bar_count': len(rows),
            'expected_bar_count': expected,
            'complete': len(rows) == expected,
        })
    return result


def load_symbol(symbol: str) -> tuple[pd.DataFrame, dict]:
    path = DATA / f'{symbol}_1m_sample.csv'
    df = pd.read_csv(path)
    required = {'timestamp', 'open', 'high', 'low', 'close', 'volume'}
    if not required.issubset(df.columns):
        raise ValueError(f'{symbol}: missing columns {required - set(df.columns)}')
    null_values = int(df[list(required)].isna().sum().sum())
    if null_values:
        raise ValueError(f'{symbol}: {null_values} null values in required fields')
    df['timestamp_utc'] = pd.to_datetime(df['timestamp'], utc=True, errors='coerce')
    if df['timestamp_utc'].isna().any():
        raise ValueError(f'{symbol}: invalid timestamps')
    df['timestamp_local'] = df['timestamp_utc'].dt.tz_convert(NY)
    df = df.sort_values('timestamp_utc').reset_index(drop=True)
    if df['timestamp_utc'].duplicated().any():
        raise ValueError(f'{symbol}: duplicate timestamps')
    mins = df['timestamp_local'].dt.hour * 60 + df['timestamp_local'].dt.minute
    dates = []
    for ts, minute in zip(df['timestamp_local'], mins, strict=True):
        local_date = ts.date()
        if minute >= 18 * 60:
            dates.append(local_date + timedelta(days=1))
        elif minute < 17 * 60:
            dates.append(local_date)
        else:
            dates.append(None)
    df['trading_date'] = dates
    df = df[df['trading_date'].notna()].copy()
    bad_ohlc = ((df['low'] > df['open']) | (df['low'] > df['close']) |
                (df['high'] < df['open']) | (df['high'] < df['close']) |
                (df['volume'] < 0))
    prices = df[['open', 'high', 'low', 'close']].to_numpy().ravel()
    off_tick = sum(abs(value / 0.25 - round(value / 0.25)) > 1e-7 for value in prices)
    counts = df.groupby('trading_date').size()
    observed_short = sorted(str(day) for day, count in counts.items() if count == OBSERVED_SHORT_MINUTES)
    irregular = {str(day): int(count) for day, count in counts.items()
                 if count not in (FULL_SESSION_MINUTES, OBSERVED_SHORT_MINUTES)}
    summary = {
        'rows': int(len(df)),
        'null_values_in_required_fields': null_values,
        'trading_sessions': int(len(counts)),
        'date_range': [str(counts.index.min()), str(counts.index.max())],
        'full_1380_minute_sessions': int((counts == FULL_SESSION_MINUTES).sum()),
        'observed_1140_minute_sessions': int((counts == OBSERVED_SHORT_MINUTES).sum()),
        'other_session_lengths': irregular,
        'observed_short_session_dates': observed_short,
        'min_session_rows': int(counts.min()),
        'median_session_rows': float(counts.median()),
        'max_session_rows': int(counts.max()),
        'bad_ohlc_or_negative_volume_rows': int(bad_ohlc.sum()),
        'off_tick_price_values_0_25_grid': int(off_tick),
        'duplicate_timestamps': 0,
    }
    return df, summary


def audit() -> dict:
    frames = {}
    summaries = {}
    for symbol in ('ES', 'NQ', 'MNQ'):
        frames[symbol], summaries[symbol] = load_symbol(symbol)
    indexes = {symbol: set(frame['timestamp_utc']) for symbol, frame in frames.items()}
    common = indexes['ES'] & indexes['NQ'] & indexes['MNQ']
    timestamp_differences = {
        'ES_only_vs_NQ': sorted(x.isoformat() for x in indexes['ES'] - indexes['NQ']),
        'NQ_only_vs_ES': sorted(x.isoformat() for x in indexes['NQ'] - indexes['ES']),
        'MNQ_only_vs_ES': sorted(x.isoformat() for x in indexes['MNQ'] - indexes['ES']),
        'all_three_common': len(common),
    }
    counts_by_symbol = {symbol: frame.groupby('trading_date').size().to_dict() for symbol, frame in frames.items()}
    all_dates = sorted(set().union(*(set(counts) for counts in counts_by_symbol.values())))
    expected_by_date = {
        day: expected_session_minutes([counts_by_symbol[symbol].get(day, 0) for symbol in ('ES', 'NQ', 'MNQ')])
        for day in all_dates
    }
    timeframe_counts = {}
    session_details = {}
    derived_rows = {symbol: {str(tf): [] for tf in TIMEFRAMES if tf > 1} for symbol in frames}
    for symbol, frame in frames.items():
        tf_counts = {str(tf): {'bars': 0, 'complete': 0, 'incomplete': 0} for tf in TIMEFRAMES}
        details = {}
        for trading_date, group in frame.groupby('trading_date', sort=True):
            group = group.sort_values('timestamp_local')
            rows = []
            for row in group.itertuples(index=False):
                rows.append({
                    'timestamp': row.timestamp_local.to_pydatetime(),
                    'trading_date': trading_date,
                    'open': row.open, 'high': row.high, 'low': row.low,
                    'close': row.close, 'volume': row.volume,
                })
            observed_count = len(rows)
            expected_session = expected_by_date[trading_date]
            start = session_open_for(trading_date)
            offsets = [session_offset(x['timestamp'], trading_date) for x in rows]
            missing = []
            if expected_session == FULL_SESSION_MINUTES:
                present = set(offsets)
                missing = [start + timedelta(minutes=i) for i in range(FULL_SESSION_MINUTES) if i not in present]
            details[str(trading_date)] = {
                'observed_minutes': observed_count,
                'expected_session_minutes_assumed': expected_session,
                'first_local_bar': rows[0]['timestamp'].isoformat(),
                'last_local_bar': rows[-1]['timestamp'].isoformat(),
                'missing_minute_count': len(missing),
                'missing_minute_timestamps': [x.isoformat() for x in missing[:20]],
                'timeframes': {},
            }
            for tf in TIMEFRAMES:
                bars = aggregate_session(rows, tf, expected_session)
                complete = sum(bool(x['complete']) for x in bars)
                incomplete = len(bars) - complete
                tf_counts[str(tf)]['bars'] += len(bars)
                tf_counts[str(tf)]['complete'] += complete
                tf_counts[str(tf)]['incomplete'] += incomplete
                details[str(trading_date)]['timeframes'][str(tf)] = {
                    'bars': len(bars), 'complete': complete, 'incomplete': incomplete,
                }
                if tf > 1:
                    derived_rows[symbol][str(tf)].extend(bars)
        timeframe_counts[symbol] = tf_counts
        session_details[symbol] = details
    derived_dir = ROOT / 'data' / 'derived' / 'fede_full_session'
    derived_dir.mkdir(parents=True, exist_ok=True)
    derived_files = {}
    for symbol, by_tf in derived_rows.items():
        for tf, rows in by_tf.items():
            output_path = derived_dir / f'{symbol}_{tf}m.parquet'
            pd.DataFrame(rows).to_parquet(output_path, index=False)
            derived_files[f'{symbol}_{tf}m'] = {
                'path': str(output_path.relative_to(ROOT)),
                'rows': len(rows),
                'bytes': output_path.stat().st_size,
            }
    report = {
        'status': 'full_session_audit_no_interpolation',
        'source': 'MultiAlphas public ES/NQ/MNQ 1-minute CSV samples',
        'source_url': 'https://multialphas.com/en/tools/free-futures-data/',
        'cme_hours_source_url': 'https://www.cmegroup.com/markets/equities/nasdaq/e-mini-nasdaq-100.timeAndSales.html',
        'timestamp_convention': 'UTC, bar start; converted to America/New_York using timezone database',
        'session_convention': 'CME equity index session 18:00 previous calendar day to 17:00 trading date; 17:00-18:00 maintenance excluded',
        'expected_full_session_minutes': FULL_SESSION_MINUTES,
        'observed_short_session_minutes': OBSERVED_SHORT_MINUTES,
        'symbols': summaries,
        'timestamp_alignment': timestamp_differences,
        'session_length_inference': 'cross-symbol median row count per trading date; observed 1,140-minute sessions are flagged; 1,379-minute sessions remain expected 1,380 with one missing bar',
        'observed_short_session_dates_common': [str(day) for day in all_dates if expected_by_date[day] == OBSERVED_SHORT_MINUTES],
        'aggregated_timeframes_minutes': list(TIMEFRAMES),
        'timeframe_quality_totals': timeframe_counts,
        'derived_files': derived_files,
        'session_details': session_details,
        'limitations': [
            'Three dates have 1,140 observed minutes in all three instruments; they are flagged, not expanded.',
            'Several ES sessions have one missing minute; missing timestamps are listed and no prices are interpolated.',
            'Seven timestamps appear in NQ/MNQ but not ES; SMT calculations must use synchronized timestamps only.',
            '4-hour bars are anchored at the 18:00 ET session open; this is an explicit engineering convention to compare with chart-platform bar boundaries.',
            'Derived 5m, 15m, 1h, 4h and daily bars are anchored to 18:00 ET; this convention must be compared with chart-platform boundaries.',
            'The 1-minute sample supports OHLCV context but not true aggressor-side volume, BBO or market depth.'
        ],
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report


def main():
    report = audit()
    print(json.dumps({
        'status': report['status'],
        'symbols': report['symbols'],
        'timestamp_alignment': report['timestamp_alignment'],
        'timeframe_quality_totals': report['timeframe_quality_totals'],
        'output': str(OUT),
    }, indent=2))

if __name__ == '__main__':
    main()
