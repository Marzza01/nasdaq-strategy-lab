"""Auditable integrity checks for synchronized 1-minute ES/NQ/MNQ CSV samples."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd

REQUIRED = ('timestamp', 'open', 'high', 'low', 'close', 'volume')
SYMBOLS = ('ES', 'NQ', 'MNQ')
TICK_SIZE = {'ES': 0.25, 'NQ': 0.25, 'MNQ': 0.25}
POINT_VALUE = {'ES': 50.0, 'NQ': 20.0, 'MNQ': 2.0}
ET_ZONE = 'America/New_York'


def audit_frame(symbol: str, source: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    if symbol not in SYMBOLS:
        raise ValueError(f'unsupported symbol: {symbol}')
    missing = sorted(set(REQUIRED) - set(source.columns))
    if missing:
        raise ValueError(f'{symbol}: missing columns {missing}')
    frame = source.loc[:, REQUIRED].copy()
    parsed = pd.to_datetime(frame['timestamp'], errors='raise')
    if parsed.dt.tz is None:
        raise ValueError(f'{symbol}: timestamps must include an explicit timezone')
    frame['timestamp'] = parsed.dt.tz_convert('UTC')
    for col in REQUIRED[1:]:
        frame[col] = pd.to_numeric(frame[col], errors='raise')
    if frame.isna().any().any():
        raise ValueError(f'{symbol}: null values present')
    if frame['timestamp'].duplicated().any():
        raise ValueError(f'{symbol}: duplicate timestamps')
    if not frame['timestamp'].is_monotonic_increasing:
        raise ValueError(f'{symbol}: timestamps are not sorted')
    valid = (
        (frame['low'] <= frame['open']) &
        (frame['low'] <= frame['close']) &
        (frame['high'] >= frame['open']) &
        (frame['high'] >= frame['close']) &
        (frame['low'] <= frame['high']) &
        (frame['volume'] >= 0)
    )
    if not bool(valid.all()):
        raise ValueError(f'{symbol}: invalid OHLCV rows: {int((~valid).sum())}')
    prices = frame.loc[:, ['open', 'high', 'low', 'close']].to_numpy(dtype=float)
    aligned = np.isclose(prices / TICK_SIZE[symbol], np.round(prices / TICK_SIZE[symbol]), rtol=0.0, atol=1e-7)
    if not bool(aligned.all()):
        raise ValueError(f'{symbol}: prices off {TICK_SIZE[symbol]} tick grid: {int((~aligned).sum())}')

    local = frame['timestamp'].dt.tz_convert(ET_ZONE)
    minute = local.dt.hour * 60 + local.dt.minute
    rth = frame.loc[(minute >= 9 * 60 + 30) & (minute < 11 * 60 + 30)].copy()
    rth['session'] = local.loc[rth.index].dt.strftime('%Y-%m-%d')
    counts = rth.groupby('session').size()
    complete = sorted(counts[counts == 120].index.tolist())
    incomplete = {day: int(count) for day, count in counts[counts != 120].items()}
    for day in complete:
        stamps = rth.loc[rth['session'] == day, 'timestamp']
        delta = stamps.diff().dropna().dt.total_seconds()
        if len(stamps) != 120 or not bool((delta == 60).all()):
            raise ValueError(f'{symbol}: malformed 09:30-11:30 ET session {day}')
    return frame, {
        'rows': int(len(frame)),
        'first_utc': frame['timestamp'].iloc[0].isoformat(),
        'last_utc': frame['timestamp'].iloc[-1].isoformat(),
        'duplicate_timestamps': 0,
        'null_cells': 0,
        'invalid_ohlcv_rows': 0,
        'off_tick_prices': 0,
        'tick_size': TICK_SIZE[symbol],
        'point_value_usd': POINT_VALUE[symbol],
        'rth_sessions_seen': int(len(counts)),
        'complete_rth_sessions': complete,
        'incomplete_rth_sessions': incomplete,
        'sha256': None,
    }


def audit_frames(frames: dict[str, pd.DataFrame]) -> dict:
    if set(frames) != set(SYMBOLS):
        raise ValueError(f'expected exactly {SYMBOLS}; received {tuple(sorted(frames))}')
    clean, summaries = {}, {}
    for symbol in SYMBOLS:
        clean[symbol], summaries[symbol] = audit_frame(symbol, frames[symbol])
    session_sets = {s: set(summaries[s]['complete_rth_sessions']) for s in SYMBOLS}
    if not (session_sets['ES'] == session_sets['NQ'] == session_sets['MNQ']):
        raise ValueError('complete RTH session sets differ across ES/NQ/MNQ')
    common = sorted(session_sets['ES'])
    if not common:
        raise ValueError('no common complete RTH sessions')
    grouped_stamps = {}
    for symbol in SYMBOLS:
        local = clean[symbol]['timestamp'].dt.tz_convert(ET_ZONE)
        mask = (local.dt.hour * 60 + local.dt.minute >= 570) & (local.dt.hour * 60 + local.dt.minute < 690)
        rth = pd.DataFrame({'session': local.loc[mask].dt.strftime('%Y-%m-%d'), 'timestamp': clean[symbol].loc[mask, 'timestamp']})
        grouped_stamps[symbol] = {day: group['timestamp'].tolist() for day, group in rth.groupby('session', sort=True)}
    aligned_bars = 0
    for day in common:
        stamps = {symbol: grouped_stamps[symbol][day] for symbol in SYMBOLS}
        if not (stamps['ES'] == stamps['NQ'] == stamps['MNQ']):
            raise ValueError(f'ES/NQ/MNQ timestamps not aligned on {day}')
        aligned_bars += len(stamps['ES'])
    return {
        'status': 'PASS_WITH_PROVENANCE_LIMITATION',
        'session_timezone': ET_ZONE,
        'session_window': '09:30-11:30 local New York time; 120 one-minute bars, bar start inclusive/end exclusive',
        'common_complete_sessions': len(common),
        'first_session': common[0],
        'last_session': common[-1],
        'aligned_rth_bars_per_symbol': aligned_bars,
        'symbols': summaries,
        'limitations': [
            'OHLCV only; no aggressor side, bid/ask quotes, or market depth.',
            'The public sample page does not identify dated contracts or document its continuous-series rollover/adjustment method.',
            'A clean OHLCV file does not establish realistic fills or strategy profitability.'
        ]
    }


def audit_directory(root: Path) -> dict:
    frames, hashes = {}, {}
    for symbol in SYMBOLS:
        path = root / f'{symbol}_1m_sample.csv'
        if not path.is_file():
            raise FileNotFoundError(path)
        hashes[symbol] = hashlib.sha256(path.read_bytes()).hexdigest()
        frames[symbol] = pd.read_csv(path)
    report = audit_frames(frames)
    for symbol in SYMBOLS:
        report['symbols'][symbol]['sha256'] = hashes[symbol]
    report['source'] = 'MultiAlphas free 1-minute futures sample'
    report['source_url'] = 'https://multialphas.com/en/tools/free-futures-data/'
    report['bar_timestamp_convention'] = 'UTC, bar start'
    report['audited_files'] = {s: f'{s}_1m_sample.csv' for s in SYMBOLS}
    return report


def main() -> None:
    root = Path(__file__).resolve().parent / 'data' / 'multialphas_sample'
    report = audit_directory(root)
    output = Path(__file__).resolve().parent / 'reports' / 'market_data_audit.json'
    output.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'symbols'}, indent=2))
    for symbol, details in report['symbols'].items():
        print(symbol, json.dumps({k: v for k, v in details.items() if k != 'complete_rth_sessions'}))

if __name__ == '__main__':
    main()
