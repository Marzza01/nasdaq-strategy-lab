"""Independent reconciliation of raw trade prints against supplied 1m bars."""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / 'data' / 'sample' / 'es-nq-tick-sample-2026-11-09'
OUTPUT = ROOT / 'reports' / 'tick_bar_reconciliation_2026-11-09.json'
FIELDS = ('open', 'high', 'low', 'close', 'volume', 'trade_count')


def aggregate_ticks(ticks: pd.DataFrame) -> pd.DataFrame:
    required = {'ts', 'price', 'volume', 'trade_count'}
    if not required.issubset(ticks.columns):
        raise ValueError(f'missing tick fields: {sorted(required - set(ticks.columns))}')
    frame = ticks.copy()
    frame['ts'] = pd.to_datetime(frame['ts'], utc=True, errors='raise', format='mixed')
    for field in ('price', 'volume', 'trade_count'):
        frame[field] = pd.to_numeric(frame[field], errors='raise')
    if frame['ts'].isna().any() or frame[['price', 'volume', 'trade_count']].isna().any().any():
        raise ValueError('null values in tick input')
    if not frame['ts'].is_monotonic_increasing:
        raise ValueError('tick timestamps are not ordered')
    if (frame[['volume', 'trade_count']] < 0).any().any():
        raise ValueError('negative volume or trade_count')
    frame['minute'] = frame['ts'].dt.floor('min')
    return (frame.groupby('minute', sort=True)
            .agg(open=('price', 'first'), high=('price', 'max'), low=('price', 'min'),
                 close=('price', 'last'), volume=('volume', 'sum'),
                 trade_count=('trade_count', 'sum'))
            .reset_index().rename(columns={'minute': 'ts'}))


def reconcile(ticks: pd.DataFrame, bars: pd.DataFrame, tolerance: float = 0.0) -> dict:
    required = {'ts', *FIELDS}
    if not required.issubset(bars.columns):
        raise ValueError(f'missing bar fields: {sorted(required - set(bars.columns))}')
    expected = aggregate_ticks(ticks)
    supplied = bars.copy()
    supplied['ts'] = pd.to_datetime(supplied['ts'], utc=True, errors='raise', format='mixed')
    if supplied['ts'].duplicated().any():
        raise ValueError('duplicate supplied minute bars')
    if not supplied['ts'].is_monotonic_increasing:
        raise ValueError('supplied minute bars are not ordered')
    merged = expected.merge(supplied, on='ts', how='outer', suffixes=('_ticks', '_bars'), indicator=True)
    missing = int((merged['_merge'] == 'left_only').sum())
    extra = int((merged['_merge'] == 'right_only').sum())
    mismatches = {}
    max_abs_diff = {}
    for field in FIELDS:
        left = pd.to_numeric(merged[f'{field}_ticks'], errors='coerce')
        right = pd.to_numeric(merged[f'{field}_bars'], errors='coerce')
        diff = (left - right).abs()
        mismatches[field] = int((diff > tolerance).sum())
        max_abs_diff[field] = float(diff.max()) if diff.notna().any() else None
    return {
        'status': 'pass' if missing == 0 and extra == 0 and not any(mismatches.values()) else 'fail',
        'tick_rows': int(len(ticks)), 'reconstructed_minutes': int(len(expected)),
        'supplied_minutes': int(len(supplied)), 'missing_bars': missing,
        'extra_bars': extra, 'field_mismatches': mismatches,
        'max_absolute_difference': max_abs_diff,
        'compared_fields': list(FIELDS), 'tolerance': tolerance,
    }


def run_audit(sample_dir=SAMPLE):
    results = {}
    for symbol in ('NQ', 'ES'):
        ticks = pd.read_parquet(sample_dir / f'{symbol}Z6_2026-11-09_ticks.parquet')
        bars = pd.read_parquet(sample_dir / f'{symbol}_2026-11-09_1m.parquet')
        result = reconcile(ticks, bars, tolerance=0.0)
        results[symbol] = result
    report = {
        'status': 'pass' if all(x['status'] == 'pass' for x in results.values()) else 'fail',
        'date': '2026-11-09',
        'method': 'rebuild OHLCV and trade_count from ordered raw trade prints grouped by UTC minute; compare exact minute keys and all six fields',
        'markets': results,
        'limitations': [
            'This validates internal consistency between the supplied tick and bar files, not exchange completeness or independent vendor accuracy.',
            'It does not provide BBO, resting depth, queue position, or MBO.',
            'It is a one-day data-integrity check, not strategy performance validation.'
        ]
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report


if __name__ == '__main__':
    report = run_audit()
    print(json.dumps(report, indent=2))
    if report['status'] != 'pass':
        raise SystemExit(1)
