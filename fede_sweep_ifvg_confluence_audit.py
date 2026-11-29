"""Causal sweep-reclaim -> same-direction IFVG availability audit.

Counts candidate event pairs only. It does not claim a valid setup, choose a target,
check the single-clear-FVG path, or simulate a trade.
"""
from __future__ import annotations
from datetime import time, timedelta
import json
from pathlib import Path
import pandas as pd
from fede_full_session_data import load_symbol, ROOT
from fede_2026_ifvg import detect_ifvg_events, detect_fvgs, fvgs_on_path, fvg_mitigation_status

DERIVED = ROOT / 'data' / 'derived' / 'fede_full_session'
EVENTS_PATH = DERIVED / 'MNQ_liquidity_level_events.parquet'
OUT = ROOT / 'reports' / 'fede_sweep_ifvg_confluence_132.json'
WINDOWS = {
    'asia_0800_0930': (time(8, 0), time(9, 30)),
    'ny_am_0930_1100': (time(9, 30), time(11, 0)),
}


def _window(timestamp) -> str:
    t = timestamp.time().replace(tzinfo=None)
    for name, (start, end) in WINDOWS.items():
        if start <= t < end:
            return name
    return 'outside_strategy_windows'


def _dt(value):
    ts = pd.Timestamp(value)
    if ts.tzinfo is None:
        raise ValueError('event timestamps must be timezone-aware')
    return ts.to_pydatetime()


def _ifvg_events_for_frame(frame: pd.DataFrame, timeframe: int, timestamp_col: str, end_col: str | None) -> list[dict]:
    output = []
    for day, group in frame.groupby('trading_date', sort=True):
        group = group.sort_values(timestamp_col).reset_index(drop=True)
        bars = []
        for row in group.itertuples(index=False):
            bars.append({
                'timestamp': _dt(getattr(row, timestamp_col)),
                'o': float(row.open), 'h': float(row.high),
                'l': float(row.low), 'c': float(row.close),
            })
        events = detect_ifvg_events(bars, timeframe_minutes=timeframe)
        for event in events:
            row = group.iloc[event.inverted_index]
            available = _dt(row[end_col]) if end_col else bars[event.inverted_index]['timestamp'] + pd.Timedelta(minutes=timeframe)
            window = _window(available)
            if window == 'outside_strategy_windows':
                continue
            output.append({
                'trading_date': str(day),
                'timeframe': timeframe,
                'created_index': event.created_index,
                'inverted_index': event.inverted_index,
                'direction': event.signal_direction,
                'available_at': available,
                'window': window,
                'fvg_lower': event.lower,
                'fvg_upper': event.upper,
                'inversion_close': float(row.close),
                'inversion_high': float(row.high),
                'inversion_low': float(row.low),
            })
    return output


def collect_timeframe_frames() -> tuple[dict[int, pd.DataFrame], dict[int, tuple[str, str | None]]]:
    raw, _ = load_symbol('MNQ')
    raw['timestamp_local'] = pd.to_datetime(raw['timestamp_local'])
    frames = {1: raw}
    columns = {1: ('timestamp_local', None)}
    for timeframe in (5, 15):
        frame = pd.read_parquet(DERIVED / f'MNQ_{timeframe}m.parquet')
        frame = frame.loc[frame['complete'].astype(bool)].copy()
        frame['timestamp'] = pd.to_datetime(frame['timestamp'], utc=True).dt.tz_convert('America/New_York')
        frame['bucket_end'] = pd.to_datetime(frame['bucket_end'], utc=True).dt.tz_convert('America/New_York')
        frames[timeframe] = frame
        columns[timeframe] = ('timestamp', 'bucket_end')
    return frames, columns


def collect_ifvg_events(frames: dict[int, pd.DataFrame] | None = None) -> dict[int, list[dict]]:
    if frames is None:
        frames, columns = collect_timeframe_frames()
    else:
        columns = {1: ('timestamp_local', None), 5: ('timestamp', 'bucket_end'), 15: ('timestamp', 'bucket_end')}
    result = {}
    for timeframe, frame in frames.items():
        timestamp_col, end_col = columns[timeframe]
        result[timeframe] = _ifvg_events_for_frame(frame, timeframe, timestamp_col, end_col)
    return result


def audit_fvg_path(matches: list[dict], frame: pd.DataFrame, timeframe: int,
                   timestamp_col: str) -> list[dict]:
    """Count geometric, untouched and not-fully-filled FVG zones on candidate paths.

    Mitigation definitions are engineering sensitivities, not source-confirmed
    interpretations of Fede's phrase "clear FVG".
    """
    if not matches:
        return matches
    zones_by_day = {}
    bars_by_day = {}
    for day, group in frame.groupby('trading_date', sort=True):
        group = group.sort_values(timestamp_col).reset_index(drop=True)
        bars = [{
            'timestamp': _dt(row[timestamp_col]),
            'open': float(row['open']), 'high': float(row['high']),
            'low': float(row['low']), 'close': float(row['close']),
        } for _, row in group.iterrows()]
        bars_by_day[str(day)] = bars
        zones_by_day[str(day)] = detect_fvgs(bars, timeframe_minutes=timeframe)
    audited = []
    for match in matches:
        result = dict(match)
        target = result.get('candidate_target_price')
        day = result['trading_date']
        if target is None:
            result.update({
                'fvg_path_count': None,
                'fvg_path_count_untouched': None,
                'fvg_path_count_not_fully_filled': None,
                'exactly_one_fvg_on_path': None,
                'exactly_one_untouched_fvg_on_path': None,
                'exactly_one_not_fully_filled_fvg_on_path': None,
                'fvg_path_zone_ids': [],
            })
        else:
            zones = fvgs_on_path(
                zones_by_day.get(day, []),
                result['inversion_close'], float(target),
                as_of_index=int(result['ifvg_inverted_index']),
            )
            bars = bars_by_day.get(day, [])
            statuses = [fvg_mitigation_status(z, bars, as_of_index=int(result['ifvg_inverted_index']))
                        for z in zones]
            untouched = [z for z, status in zip(zones, statuses, strict=True) if not status['touched']]
            not_fully_filled = [z for z, status in zip(zones, statuses, strict=True) if not status['fully_filled']]
            result.update({
                'fvg_path_count': len(zones),
                'fvg_path_count_untouched': len(untouched),
                'fvg_path_count_not_fully_filled': len(not_fully_filled),
                'exactly_one_fvg_on_path': len(zones) == 1,
                'exactly_one_untouched_fvg_on_path': len(untouched) == 1,
                'exactly_one_not_fully_filled_fvg_on_path': len(not_fully_filled) == 1,
                'fvg_path_zone_ids': [z.created_index for z in zones],
                'fvg_path_zone_status': [
                    {'created_index': z.created_index, 'direction': z.direction,
                     'touched': status['touched'], 'fully_filled': status['fully_filled'],
                     'first_touch_index': status['first_touch_index'],
                     'first_full_fill_index': status['first_full_fill_index']}
                    for z, status in zip(zones, statuses, strict=True)
                ],
            })
        audited.append(result)
    return audited


def _ifvg_key(event: dict) -> tuple:
    return (
        str(event['trading_date']),
        int(event['timeframe']),
        int(event['created_index']),
        int(event['inverted_index']),
    )


def same_bar_ambiguous_pairs(sweeps: pd.DataFrame, ifvgs: list[dict]) -> int:
    """Count directionally aligned same-close overlaps whose intrabar order is unknown."""
    if sweeps.empty or not ifvgs:
        return 0
    candidates = sweeps.loc[sweeps['event_type'] == 'reclaim_candidate'].copy()
    if 'available_at_et' in candidates.columns:
        candidates['available_at'] = candidates['available_at_et'].map(_dt)
    elif 'timestamp_et' in candidates.columns:
        candidates['available_at'] = candidates['timestamp_et'].map(lambda value: _dt(value) + timedelta(minutes=1))
    else:
        raise ValueError('sweep event log needs available_at_et or timestamp_et')
    candidates['window'] = candidates['available_at'].map(_window)
    candidates = candidates.loc[candidates['window'].isin(WINDOWS.keys())]
    count = 0
    for sweep in candidates.itertuples(index=False):
        direction = -1 if sweep.level_side == 'high' else 1
        count += sum(
            event['trading_date'] == str(sweep.trading_date)
            and event['window'] == sweep.window
            and event['direction'] == direction
            and event['available_at'] == sweep.available_at
            for event in ifvgs
        )
    return count


def match_sweeps_to_ifvg(sweeps: pd.DataFrame, ifvgs: list[dict]) -> list[dict]:
    """Greedy one-to-one match; IFVG must confirm strictly after the sweep close.

    Same-close overlaps are excluded because 1m OHLC cannot establish intrabar order.
    Each IFVG event can confirm at most one candidate sweep within a timeframe.
    """
    if sweeps.empty or not ifvgs:
        return []
    candidates = sweeps.loc[sweeps['event_type'] == 'reclaim_candidate'].copy()
    if 'available_at_et' in candidates.columns:
        candidates['available_at'] = candidates['available_at_et'].map(_dt)
    elif 'timestamp_et' in candidates.columns:
        candidates['available_at'] = candidates['timestamp_et'].map(lambda value: _dt(value) + timedelta(minutes=1))
    else:
        raise ValueError('sweep event log needs available_at_et or timestamp_et')
    candidates['window'] = candidates['available_at'].map(_window)
    candidates = candidates.loc[candidates['window'].isin(WINDOWS.keys())].copy()
    candidates = candidates.sort_values(['available_at', 'trading_date', 'level_name']).reset_index(drop=True)
    ordered_ifvgs = sorted(ifvgs, key=lambda x: (x['available_at'], x['trading_date'], x['created_index'], x['inverted_index']))
    used_ifvg_keys = set()
    matches = []
    for sweep in candidates.itertuples(index=False):
        direction = -1 if sweep.level_side == 'high' else 1
        possible = [event for event in ordered_ifvgs
                    if _ifvg_key(event) not in used_ifvg_keys
                    and event['trading_date'] == str(sweep.trading_date)
                    and event['window'] == sweep.window
                    and event['direction'] == direction
                    and event['available_at'] > sweep.available_at]
        if not possible:
            continue
        event = possible[0]
        used_ifvg_keys.add(_ifvg_key(event))
        if direction > 0:
            target_options = [
                (name, getattr(sweep, name, None))
                for name in ('prev_day_high', 'prev_week_high')
            ]
            eligible_targets = [(name, float(value)) for name, value in target_options
                                if value is not None and pd.notna(value) and float(value) > float(event['inversion_close'])]
            target_name, target_price = min(eligible_targets, key=lambda item: item[1]) if eligible_targets else (None, None)
        else:
            target_options = [
                (name, getattr(sweep, name, None))
                for name in ('prev_day_low', 'prev_week_low')
            ]
            eligible_targets = [(name, float(value)) for name, value in target_options
                                if value is not None and pd.notna(value) and float(value) < float(event['inversion_close'])]
            target_name, target_price = max(eligible_targets, key=lambda item: item[1]) if eligible_targets else (None, None)
        matches.append({
            'trading_date': str(sweep.trading_date),
            'level_name': sweep.level_name,
            'level_price': float(sweep.level_price),
            'sweep_direction': direction,
            'window': sweep.window,
            'sweep_available_at': sweep.available_at.isoformat(),
            'ifvg_available_at': event['available_at'].isoformat(),
            'ifvg_timeframe_minutes': event['timeframe'],
            'ifvg_created_index': event['created_index'],
            'ifvg_inverted_index': event['inverted_index'],
            'same_bar_close': False,
            'minutes_after_sweep': (event['available_at'] - sweep.available_at).total_seconds() / 60,
            'fvg_lower': event['fvg_lower'],
            'fvg_upper': event['fvg_upper'],
            'inversion_close': event['inversion_close'],
            'candidate_target_name': target_name,
            'candidate_target_price': target_price,
            'candidate_target_distance_points': (abs(float(target_price) - float(event['inversion_close'])) if target_price is not None else None),
        })
    return matches


def main() -> None:
    if not EVENTS_PATH.is_file():
        raise FileNotFoundError('Run fede_liquidity_events.py first')
    sweeps = pd.read_parquet(EVENTS_PATH)
    frames, frame_columns = collect_timeframe_frames()
    ifvgs_by_tf = collect_ifvg_events(frames)
    results = {}
    for timeframe, ifvgs in ifvgs_by_tf.items():
        matches = match_sweeps_to_ifvg(sweeps, ifvgs)
        matches = audit_fvg_path(matches, frames[timeframe], timeframe, frame_columns[timeframe][0])
        match_frame = pd.DataFrame(matches)
        match_path = DERIVED / f'MNQ_sweep_ifvg_matches_{timeframe}m.parquet'
        match_frame.to_parquet(match_path, index=False)
        raw_sweeps = sweeps.loc[(sweeps['event_type'] == 'reclaim_candidate') & sweeps['window'].isin(WINDOWS.keys())]
        results[f'{timeframe}m'] = {
            'ifvg_events_in_windows': len(ifvgs),
            'sweep_reclaim_candidates_in_windows': int(len(raw_sweeps)),
            'strictly_later_directionally_aligned_pairs': len(matches),
            'unique_sweep_sessions_matched': int(match_frame['trading_date'].nunique()) if not match_frame.empty else 0,
            'unique_ifvg_events_used': len({(x['trading_date'], x['ifvg_timeframe_minutes'], x['ifvg_created_index'], x['ifvg_inverted_index']) for x in matches}),
            'same_bar_ambiguous_pairs_excluded': same_bar_ambiguous_pairs(sweeps, ifvgs),
            'sweep_reclaim_candidates_unmatched': int(len(raw_sweeps) - len(matches)),
            'matches_with_candidate_target': int(match_frame['candidate_target_price'].notna().sum()) if not match_frame.empty else 0,
            'matches_with_exactly_one_geometric_fvg_on_path': int(match_frame['exactly_one_fvg_on_path'].fillna(False).sum()) if not match_frame.empty else 0,
            'matches_with_exactly_one_untouched_fvg_on_path': int(match_frame['exactly_one_untouched_fvg_on_path'].fillna(False).sum()) if not match_frame.empty else 0,
            'matches_with_exactly_one_not_fully_filled_fvg_on_path': int(match_frame['exactly_one_not_fully_filled_fvg_on_path'].fillna(False).sum()) if not match_frame.empty else 0,
            'matches_with_zero_geometric_fvgs_on_path': int((pd.to_numeric(match_frame['fvg_path_count'], errors='coerce') == 0).sum()) if not match_frame.empty else 0,
            'matches_with_multiple_geometric_fvgs_on_path': int((pd.to_numeric(match_frame['fvg_path_count'], errors='coerce') > 1).sum()) if not match_frame.empty else 0,
            'median_minutes_after_sweep': float(match_frame['minutes_after_sweep'].median()) if not match_frame.empty else None,
            'matches_by_window': match_frame['window'].value_counts().to_dict() if not match_frame.empty else {},
            'path': str(match_path.relative_to(ROOT)),
        }
    matched_sessions_by_tf = {
        str(timeframe): sorted({str(x['trading_date']) for x in matches})
        for timeframe, matches in ((tf, match_sweeps_to_ifvg(sweeps, ifvgs)) for tf, ifvgs in ifvgs_by_tf.items())
    }
    all_matched_sessions = sorted(set().union(*(set(days) for days in matched_sessions_by_tf.values())))
    report = {
        'status': 'causal_candidate_event_matching_not_strategy_backtest',
        'unique_sessions_with_strict_match_any_timeframe': len(all_matched_sessions),
        'matched_sessions_by_timeframe': {tf: len(days) for tf, days in matched_sessions_by_tf.items()},
        'instrument': 'MNQ',
        'sessions': 132,
        'sweep_reference_levels': ['prev_day_high', 'prev_day_low', 'prev_week_high', 'prev_week_low'],
        'sweep_definition_used_for_audit': 'first 1m range penetration from the inside followed by a close back inside; reclaim is a candidate only, not a source-confirmed universal sweep definition',
        'matching_rule': 'same trading date and window, directionally aligned IFVG, strict IFVG close after sweep reclaim close; one-to-one within each timeframe',
        'candidate_target_rule': 'nearest prior-day/prior-week opposing high or low beyond the IFVG inversion close; a research proxy, not a source-confirmed universal target rule',
        'fvg_path_rule': 'count same-day timeframe FVG zones created by the inversion index whose geometry intersects the open segment to the candidate target; report all zones, untouched zones, and zones not fully filled as separate engineering sensitivities',
        'results': results,
        'limitations': [
            'Only PDH/PDL/PWH/PWL are scanned; no protected swing, EQH/EQL, inducement, Asia/London liquidity or manually selected external swing.',
            'A reclaim is a research candidate, not an official universal Fede sweep rule.',
            'Matching IFVG does not validate Daily Bias, HTF clarity, candidate target correctness, source-specific clear-FVG interpretation, or the three 2026 model-specific rules.',
            'Matching is greedy and one-to-one within each timeframe; the same market move may still appear at multiple timeframes.',
            'Candidate targets use only prior-day/prior-week extremes and are not a complete external-liquidity map.',
            'FVG path counts include separate all/untouched/not-fully-filled sensitivities; touch/full-fill definitions are engineering proxies, not confirmed source rules, and visual clarity is not assessed.',
            'Same-close sweep/IFVG overlaps are excluded because 1m OHLC cannot establish their intrabar order.',
            'No entry, stop, target, costs, execution or P&L are simulated.'
        ],
    }
    OUT.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
