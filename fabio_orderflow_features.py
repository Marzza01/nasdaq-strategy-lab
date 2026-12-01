"""Fabio order-flow feature extraction from executed NQ trade prints.

Feature engineering only: no entries, stops, fills, P&L, MBO reconstruction, or
claim that this reproduces Fabio's proprietary NASDAQ Effort indicator.
"""
from __future__ import annotations
from datetime import time
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / 'data' / 'sample' / 'es-nq-tick-sample-2026-11-09' / 'NQZ6_2026-11-09_ticks.parquet'
OUT = ROOT / 'reports' / 'fabio_orderflow_features_2026-11-28.json'
DERIVED = ROOT / 'data' / 'derived' / 'fabio_orderflow'
NY = 'America/New_York'
TICK_SIZE = 0.25
VALUE_AREA_FRACTION = 0.68
RTH_START = time(9, 30)
RTH_END = time(16, 0)
TIMEFRAMES = (3, 5)


def validate_ticks(frame: pd.DataFrame) -> dict:
    required = {'ts', 'price', 'volume', 'bid_sz', 'ask_sz', 'trade_count', 'symbol'}
    if not required.issubset(frame.columns):
        raise ValueError(f'missing tick fields: {required - set(frame.columns)}')
    df = frame.copy()
    df['ts'] = pd.to_datetime(df['ts'], utc=True, errors='coerce')
    numeric = ['price', 'volume', 'bid_sz', 'ask_sz', 'trade_count']
    for col in numeric:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    if df[list(required)].isna().any().any():
        raise ValueError('null/invalid values in required tick fields')
    if not df['ts'].is_monotonic_increasing:
        raise ValueError('tick timestamps are not ordered')
    if (df[['volume', 'bid_sz', 'ask_sz', 'trade_count']] < 0).any().any():
        raise ValueError('negative tick sizes/counts')
    if not (df['bid_sz'] + df['ask_sz'] == df['volume']).all():
        raise ValueError('bid_sz + ask_sz does not reconcile to volume; delta would be incomplete')
    prices = df['price'].to_numpy(dtype=float)
    if not (abs((prices / TICK_SIZE) - (prices / TICK_SIZE).round()) <= 1e-7).all():
        raise ValueError('off-tick traded prices')
    if df['symbol'].nunique() != 1:
        raise ValueError('tick file contains multiple contract symbols')
    return {
        'rows': int(len(df)),
        'contracts': int(df['volume'].sum()),
        'bid_executed_volume': int(df['bid_sz'].sum()),
        'ask_executed_volume': int(df['ask_sz'].sum()),
        'unclassified_volume': int((df['volume'] - df['bid_sz'] - df['ask_sz']).sum()),
        'trade_count': int(df['trade_count'].sum()),
        'symbols': sorted(df['symbol'].astype(str).unique().tolist()),
        'first_utc': df['ts'].iloc[0].isoformat(),
        'last_utc': df['ts'].iloc[-1].isoformat(),
    }


def signed_delta(bid_executed_volume: int, ask_executed_volume: int) -> int:
    """Positive means more volume executed at ask; negative means more at bid."""
    return int(ask_executed_volume) - int(bid_executed_volume)


def effort_result(delta: int, price_change_ticks: float) -> dict:
    """Describe executed aggression vs price response without labeling absorption.

    Alignment is +1 when price progresses with net aggressive flow, -1 when it
    moves against it, and 0 when delta or price progress is zero.
    """
    delta = int(delta)
    progress = float(price_change_ticks)
    delta_direction = 1 if delta > 0 else (-1 if delta < 0 else 0)
    price_direction = 1 if progress > 0 else (-1 if progress < 0 else 0)
    alignment = delta_direction * price_direction
    return {
        'delta_direction': delta_direction,
        'price_direction': price_direction,
        'aggression_progress_alignment': alignment,
        'aggression_without_progress': bool(delta_direction != 0 and price_direction == 0),
        'aggression_rejected': bool(alignment == -1),
        'delta_per_abs_price_tick': (delta / abs(progress)) if progress != 0 else None,
        'price_progress_in_delta_direction_ticks': delta_direction * progress,
    }


def value_area(hist: dict[float, int], fraction: float = VALUE_AREA_FRACTION) -> tuple[float, float, float]:
    if not hist or not 0 < fraction <= 1:
        raise ValueError('non-empty profile and fraction in (0,1] required')
    if any(volume < 0 for volume in hist.values()) or sum(hist.values()) <= 0:
        raise ValueError('profile volume must be positive')
    poc = min(hist, key=lambda price: (-hist[price], price))
    low = high = float(poc)
    total = int(hist[poc])
    target = sum(hist.values()) * fraction
    min_price, max_price = min(hist), max(hist)
    while total < target:
        left_price = round(low - TICK_SIZE, 8)
        right_price = round(high + TICK_SIZE, 8)
        left_volume = hist.get(left_price, 0) if left_price >= min_price - 1e-8 else -1
        right_volume = hist.get(right_price, 0) if right_price <= max_price + 1e-8 else -1
        if right_volume > left_volume:
            if right_volume < 0:
                break
            high = right_price
            total += max(right_volume, 0)
        else:
            if left_volume < 0:
                break
            low = left_price
            total += max(left_volume, 0)
    return float(poc), float(low), float(high)


def _profile_for_group(group: pd.DataFrame) -> tuple[dict[float, int], tuple[float, float, float]]:
    histogram: dict[float, int] = {}
    for price, volume in zip(group['price'], group['volume'], strict=True):
        key = round(float(price) / TICK_SIZE) * TICK_SIZE
        histogram[key] = histogram.get(key, 0) + int(volume)
    return histogram, value_area(histogram)


def build_orderflow_candles(frame: pd.DataFrame, timeframe_minutes: int) -> pd.DataFrame:
    if timeframe_minutes not in TIMEFRAMES:
        raise ValueError(f'timeframe must be one of {TIMEFRAMES}')
    df = frame.copy()
    df['ts'] = pd.to_datetime(df['ts'], utc=True, errors='raise')
    df['ts_et'] = df['ts'].dt.tz_convert(NY)
    local_time = df['ts_et'].dt.time
    df = df.loc[(local_time >= RTH_START) & (local_time < RTH_END)].copy()
    if df.empty:
        return pd.DataFrame()
    df['bucket_start_et'] = df['ts_et'].dt.floor(f'{timeframe_minutes}min')
    records = []
    for bucket_start, group in df.groupby('bucket_start_et', sort=True):
        group = group.sort_values('ts')
        bucket_end = bucket_start + pd.Timedelta(minutes=timeframe_minutes)
        expected_minutes = {bucket_start + pd.Timedelta(minutes=i) for i in range(timeframe_minutes)}
        observed_minutes = set(group['ts_et'].dt.floor('min').tolist())
        complete = expected_minutes.issubset(observed_minutes)
        hist, (poc, val, vah) = _profile_for_group(group)
        volume = int(group['volume'].sum())
        bid_volume = int(group['bid_sz'].sum())
        ask_volume = int(group['ask_sz'].sum())
        delta = signed_delta(bid_volume, ask_volume)
        open_price = float(group.iloc[0]['price'])
        close_price = float(group.iloc[-1]['price'])
        effort = effort_result(delta, (close_price - open_price) / TICK_SIZE)
        records.append({
            'bucket_start_et': bucket_start.isoformat(),
            'bucket_end_et': bucket_end.isoformat(),
            'timeframe_minutes': timeframe_minutes,
            'complete_minute_coverage': bool(complete),
            'observed_minutes': len(observed_minutes),
            'record_count': int(len(group)),
            'trade_count': int(group['trade_count'].sum()),
            'open': open_price,
            'high': float(group['price'].max()),
            'low': float(group['price'].min()),
            'close': close_price,
            'price_change_ticks': round((close_price - open_price) / TICK_SIZE, 4),
            'volume': volume,
            'bid_executed_volume': bid_volume,
            'ask_executed_volume': ask_volume,
            'delta': delta,
            'delta_ratio': delta / volume if volume else 0.0,
            'max_record_volume': int(group['volume'].max()),
            'max_record_share': float(group['volume'].max()) / volume if volume else 0.0,
            'price_level_count': len(hist),
            'poc': poc,
            'val': val,
            'vah': vah,
            'value_area_fraction': VALUE_AREA_FRACTION,
            'profile_volume': sum(hist.values()),
            'delta_price_disagreement': bool((delta > 0 and close_price <= open_price) or (delta < 0 and close_price >= open_price)),
            **effort,
        })
    out = pd.DataFrame(records)
    for col in ('poc', 'val', 'vah'):
        out[f'{col}_shift_ticks'] = out[col].diff() / TICK_SIZE
    out['value_area_shift_consensus'] = 0
    up = (out['poc_shift_ticks'] > 0) & (out['val_shift_ticks'] > 0) & (out['vah_shift_ticks'] > 0)
    down = (out['poc_shift_ticks'] < 0) & (out['val_shift_ticks'] < 0) & (out['vah_shift_ticks'] < 0)
    out.loc[up, 'value_area_shift_consensus'] = 1
    out.loc[down, 'value_area_shift_consensus'] = -1
    out['delta_and_value_aligned'] = (
        ((out['delta'] > 0) & (out['value_area_shift_consensus'] > 0)) |
        ((out['delta'] < 0) & (out['value_area_shift_consensus'] < 0))
    )
    return out


def summarize_candles(candles: pd.DataFrame) -> dict:
    if candles.empty:
        return {'bars': 0}
    complete = candles.loc[candles['complete_minute_coverage']]
    return {
        'bars': int(len(candles)),
        'complete_bars': int(candles['complete_minute_coverage'].sum()),
        'incomplete_bars': int((~candles['complete_minute_coverage']).sum()),
        'contracts': int(candles['volume'].sum()),
        'bid_executed_volume': int(candles['bid_executed_volume'].sum()),
        'ask_executed_volume': int(candles['ask_executed_volume'].sum()),
        'net_delta': int(candles['delta'].sum()),
        'positive_delta_bars': int((candles['delta'] > 0).sum()),
        'negative_delta_bars': int((candles['delta'] < 0).sum()),
        'delta_price_disagreement_bars': int(candles['delta_price_disagreement'].sum()),
        'aggression_without_price_progress_bars': int(candles['aggression_without_progress'].sum()),
        'aggression_rejected_bars': int(candles['aggression_rejected'].sum()),
        'aggression_progress_aligned_bars': int((candles['aggression_progress_alignment'] > 0).sum()),
        'mean_abs_delta_per_price_tick': round(float(candles['delta_per_abs_price_tick'].abs().dropna().mean()), 4) if candles['delta_per_abs_price_tick'].notna().any() else None,
        'value_area_up_bars': int((candles['value_area_shift_consensus'] > 0).sum()),
        'value_area_down_bars': int((candles['value_area_shift_consensus'] < 0).sum()),
        'delta_value_aligned_bars': int(candles['delta_and_value_aligned'].sum()),
        'mean_abs_delta_ratio': round(float(candles['delta_ratio'].abs().mean()), 4),
        'complete_bar_contracts': int(complete['volume'].sum()),
    }


def main() -> None:
    if not SAMPLE.is_file():
        raise FileNotFoundError(SAMPLE)
    raw = pd.read_parquet(SAMPLE)
    validation = validate_ticks(raw)
    raw['ts'] = pd.to_datetime(raw['ts'], utc=True, errors='raise')
    raw['ts_et'] = raw['ts'].dt.tz_convert(NY)
    rth_mask = (raw['ts_et'].dt.time >= RTH_START) & (raw['ts_et'].dt.time < RTH_END)
    rth = raw.loc[rth_mask].copy()
    outputs = {}
    DERIVED.mkdir(parents=True, exist_ok=True)
    for timeframe in TIMEFRAMES:
        candles = build_orderflow_candles(rth, timeframe)
        path = DERIVED / f'NQZ6_2026-11-09_{timeframe}m_orderflow.parquet'
        candles.to_parquet(path, index=False)
        outputs[f'{timeframe}m'] = {
            'summary': summarize_candles(candles),
            'path': str(path.relative_to(ROOT)),
            'bytes': path.stat().st_size,
        }
    report = {
        'status': 'one_day_orderflow_features_only_not_backtest',
        'source': 'Historical Futures Data per-contract NQZ6 trade sample',
        'source_url': 'https://historicalfuturesdata.com/en/docs',
        'date': '2026-11-09',
        'contract': 'NQZ6',
        'session_scope': '09:30-16:00 America/New_York; this is a feature audit window, not a confirmed Fabio-only time filter',
        'tick_validation': validation,
        'rth_rows': int(len(rth)),
        'rth_contracts': int(rth['volume'].sum()),
        'rth_bid_executed_volume': int(rth['bid_sz'].sum()),
        'rth_ask_executed_volume': int(rth['ask_sz'].sum()),
        'rth_delta': signed_delta(int(rth['bid_sz'].sum()), int(rth['ask_sz'].sum())),
        'outputs': outputs,
        'method': {
            'delta': 'ask_sz (executed at ask) minus bid_sz (executed at bid); validated bid_sz + ask_sz == volume',
            'volume_profile': 'executed contracts grouped at exact 0.25-point price levels per 3m/5m candle',
            'value_area': '68% target of candle volume expanded outward from POC; lower-first tie-break remains an engineering convention',
            'migration': 'raw shifts of POC, VAL and VAH vs previous candle; consensus flag is an engineering diagnostic, not an official Fabio threshold',
            'effort_vs_result': 'signed delta direction compared with signed close-open price progress; separate no-progress and rejected-aggression flags; neither proves passive absorption',
            'absorption_proxy': 'delta-price disagreement flag only; not proof of passive absorption',
            'large_order_proxy': 'largest trade-record volume only; not participant identity or MBO',
        },
        'limitations': [
            'Only one dated-contract day; not enough for statistical validation or a profitable backtest.',
            'Trade prints include executed bid/ask volume but no quote prices, BBO, resting depth, queue position, or market-by-order participant IDs.',
            'The proprietary NASDAQ Effort indicator cannot be reconstructed from these public fields.',
            'No entries, exits, stop trailing, scaling, partial fills, fees, slippage, or P&L are modeled.',
            'Timestamps are feed-receipt timestamps, not independently verified exchange-event latency.',
            '3m/5m candles are derived from raw trades; this feature audit is not a claim that Fabio uses these exact aggregation boundaries in every setup.',
        ],
    }
    OUT.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
