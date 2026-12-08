"""Fail-closed Fede 2026 candidate gate and pre-window review manifest.

The engine only accepts explicit evidence. It does not infer Daily Bias, visual
clarity, POIs, swings, or the under-specified third model from OHLCV. It never
places orders; accepted decisions are eligible for historical backtest only.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from math import isfinite
import json
from pathlib import Path
from typing import Any

import pandas as pd

from fede_2026_ifvg import (
    IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026,
    IFVG_RULE_SOURCE_VERSION,
    IFVG_RULE_STATUS_FOR_DEFINITIVE_2026,
)
from fede_2026_rules import (
    strategy_window,
    authorized_strategy_window,
    MIN_RISK_PERCENT,
    MAX_RISK_PERCENT,
)


BOOL_FIELDS = (
    'day_conditions_good',
    'higher_timeframe_clear',
    'liquidity_context_confirmed',
    'ifvg_confirmed',
    'clear_liquidity_target',
    'single_clear_fvg_on_path',
    'manipulation_opportunity_present',
    'manipulation_sweep_confirmed',
    'manipulation_poi_reaction_confirmed',
    'continuation_opportunity_present',
    'opening_expansion_confirmed',
    'continuation_pullback_to_poi_confirmed',
    'pullback_opportunity_present',
    'pullback_meaningful_zone_confirmed',
    'pullback_model_confirmation',
)

COMMON_FIELDS = (
    'day_conditions_good',
    'higher_timeframe_clear',
    'liquidity_context_confirmed',
    'ifvg_confirmed',
    'clear_liquidity_target',
    'single_clear_fvg_on_path',
)

REVIEW_FIELDS = (
    'daily_bias_direction',
    'trade_direction',
    *COMMON_FIELDS,
    'manipulation_opportunity_present',
    'manipulation_sweep_confirmed',
    'manipulation_poi_reaction_confirmed',
    'continuation_opportunity_present',
    'opening_expansion_confirmed',
    'continuation_pullback_to_poi_confirmed',
    'pullback_opportunity_present',
    'pullback_meaningful_zone_confirmed',
    'pullback_model_confirmation',
)


@dataclass(frozen=True)
class B2026Evidence:
    timestamp: datetime
    daily_bias_direction: int | None = None  # +1 bullish, -1 bearish, 0 unclear
    trade_direction: int | None = None       # direction of the IFVG/entry candidate
    day_conditions_good: bool | None = None
    higher_timeframe_clear: bool | None = None
    liquidity_context_confirmed: bool | None = None
    ifvg_confirmed: bool | None = None
    clear_liquidity_target: bool | None = None
    single_clear_fvg_on_path: bool | None = None
    manipulation_opportunity_present: bool | None = None
    manipulation_sweep_confirmed: bool | None = None
    manipulation_poi_reaction_confirmed: bool | None = None
    continuation_opportunity_present: bool | None = None
    opening_expansion_confirmed: bool | None = None
    continuation_pullback_to_poi_confirmed: bool | None = None
    pullback_opportunity_present: bool | None = None
    pullback_meaningful_zone_confirmed: bool | None = None
    pullback_model_confirmation: bool | None = None
    trades_taken_this_window: int = 0
    risk_percent: float = 0.5


@dataclass(frozen=True)
class B2026Decision:
    status: str
    reason: str
    window: str | None = None
    setup: str | None = None
    blockers: tuple[str, ...] = ()

    @property
    def eligible_for_backtest(self) -> bool:
        return self.status == 'eligible_for_backtest_only'


def _decision(status: str, reason: str, window: str | None = None,
              setup: str | None = None, blockers: tuple[str, ...] = ()) -> B2026Decision:
    return B2026Decision(status, reason, window, setup, blockers)


def _unknown_fields(evidence: B2026Evidence, fields: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(name for name in fields if getattr(evidence, name) is None)


def _false_fields(evidence: B2026Evidence, fields: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(name for name in fields if getattr(evidence, name) is False)


def evaluate_b2026_candidate(evidence: B2026Evidence) -> B2026Decision:
    """Evaluate the three 2026 opportunity models in the source's stated order.

    Model order:
      1. manipulation at the session open: sweep -> POI reaction -> IFVG;
      2. continuation: only after manipulation is explicitly absent, opening
         expansion -> pullback to POI -> continuation IFVG;
      3. pullback: only after both earlier opportunities are explicitly absent.

    Model 3 remains manual-review-only because the Aug-2026 transcript does not
    mechanically define its corresponding model. A missing annotation is unknown,
    never silently treated as a negative result or permission to fall through.
    """
    if not isinstance(evidence, B2026Evidence):
        raise TypeError('evidence must be B2026Evidence')
    # The legacy Asia label remains available for research manifests only.
    # It cannot become a valid 2026 candidate until the source resolves AM/PM.
    window = strategy_window(evidence.timestamp)
    if window is None:
        return _decision('blocked', 'outside_strategy_window')
    if authorized_strategy_window(evidence.timestamp) != window:
        return _decision('blocked', 'asia_window_unresolved', window)
    if not IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026:
        return _decision(
            'blocked',
            'ifvg_definition_unresolved_for_2026',
            window,
            blockers=(f'{IFVG_RULE_SOURCE_VERSION}:{IFVG_RULE_STATUS_FOR_DEFINITIVE_2026}',),
        )

    for name in BOOL_FIELDS:
        value = getattr(evidence, name)
        if value is not None and not isinstance(value, bool):
            raise TypeError(f'{name} must be bool or None')
    for name in ('daily_bias_direction', 'trade_direction'):
        value = getattr(evidence, name)
        if value is not None and (isinstance(value, bool) or value not in (-1, 0, 1)):
            raise ValueError(f'{name} must be -1, 0, 1 or None')
    if isinstance(evidence.trades_taken_this_window, bool) or not isinstance(evidence.trades_taken_this_window, int) or evidence.trades_taken_this_window < 0:
        raise ValueError('trades_taken_this_window must be a non-negative integer')
    try:
        risk = float(evidence.risk_percent)
    except (TypeError, ValueError) as exc:
        raise ValueError('risk_percent must be finite') from exc
    if not isfinite(risk):
        raise ValueError('risk_percent must be finite')
    if not MIN_RISK_PERCENT <= risk <= MAX_RISK_PERCENT:
        return _decision('blocked', 'risk_outside_source_range', window)
    if evidence.trades_taken_this_window >= 1:
        return _decision('blocked', 'one_trade_per_window_limit', window)

    direction_unknown = _unknown_fields(evidence, ('daily_bias_direction', 'trade_direction'))
    if direction_unknown:
        return _decision('needs_manual_evidence', 'directional_context_required', window,
                         blockers=direction_unknown)
    if evidence.daily_bias_direction == 0:
        return _decision('blocked', 'daily_bias_unclear', window)
    if evidence.trade_direction == 0:
        return _decision('blocked', 'trade_direction_unclear', window)
    direction_mismatch = evidence.trade_direction != evidence.daily_bias_direction

    unknown_common = _unknown_fields(evidence, COMMON_FIELDS)
    if unknown_common:
        return _decision('needs_manual_evidence', 'common_context_evidence_required', window,
                         blockers=unknown_common)
    false_common = _false_fields(evidence, COMMON_FIELDS)
    if false_common:
        return _decision('blocked', 'common_strategy_requirement_not_met', window,
                         blockers=false_common)

    # The priority is intentional. Do not bypass an incomplete earlier model.
    if evidence.manipulation_opportunity_present is None:
        return _decision('needs_manual_evidence', 'manipulation_opportunity_unclassified', window,
                         blockers=('manipulation_opportunity_present',))
    if evidence.manipulation_opportunity_present:
        fields = ('manipulation_sweep_confirmed', 'manipulation_poi_reaction_confirmed')
        unknown = _unknown_fields(evidence, fields)
        if unknown:
            return _decision('needs_manual_evidence', 'manipulation_evidence_incomplete', window,
                             'manipulation', unknown)
        failed = _false_fields(evidence, fields)
        if failed:
            return _decision('blocked', 'manipulation_sequence_not_confirmed', window,
                             'manipulation', failed)
        if direction_mismatch:
            return _decision('blocked', 'candidate_countertrend_to_daily_bias', window,
                             'manipulation', ('conservative_direction_alignment_gate',))
        return _decision('eligible_for_backtest_only', 'manipulation_candidate_complete',
                         window, 'manipulation')

    if evidence.continuation_opportunity_present is None:
        return _decision('needs_manual_evidence', 'continuation_opportunity_unclassified', window,
                         blockers=('continuation_opportunity_present',))
    if evidence.continuation_opportunity_present:
        fields = ('opening_expansion_confirmed', 'continuation_pullback_to_poi_confirmed')
        unknown = _unknown_fields(evidence, fields)
        if unknown:
            return _decision('needs_manual_evidence', 'continuation_evidence_incomplete', window,
                             'continuation', unknown)
        failed = _false_fields(evidence, fields)
        if failed:
            return _decision('blocked', 'continuation_sequence_not_confirmed', window,
                             'continuation', failed)
        if direction_mismatch:
            return _decision('blocked', 'candidate_countertrend_to_daily_bias', window,
                             'continuation', ('conservative_direction_alignment_gate',))
        return _decision('eligible_for_backtest_only', 'continuation_candidate_complete',
                         window, 'continuation')

    if evidence.pullback_opportunity_present is None:
        return _decision('needs_manual_evidence', 'pullback_opportunity_unclassified', window,
                         blockers=('pullback_opportunity_present',))
    if not evidence.pullback_opportunity_present:
        return _decision('blocked', 'no_valid_2026_setup', window)
    fields = ('pullback_meaningful_zone_confirmed', 'pullback_model_confirmation')
    unknown = _unknown_fields(evidence, fields)
    if unknown:
        return _decision('needs_manual_evidence', 'pullback_evidence_incomplete', window,
                         'pullback', unknown)
    failed = _false_fields(evidence, fields)
    if failed:
        return _decision('blocked', 'pullback_sequence_not_confirmed', window,
                         'pullback', failed)
    blockers = ['manual_source_visual_confirmation']
    if direction_mismatch:
        blockers.append('pullback_directional_alignment_not_defined_by_source')
    return _decision('manual_review_required', 'third_2026_model_not_fully_specified_by_source',
                     window, 'pullback', tuple(blockers))


def build_candidate_review_manifest(snapshots: pd.DataFrame) -> pd.DataFrame:
    """Create 1 pre-window review row per date/window, with no invented labels.

    Every HTF snapshot must end at or before context_available_at. Missing prior
    day/week context is reported, not backfilled. All strategy annotations remain
    null until a reviewer verifies them against the source charts.
    """
    required = {
        'trading_date', 'window', 'context_available_at',
        'prev_day_high', 'prev_day_low', 'prev_day_close', 'prev_day_complete',
        'prev_week_high', 'prev_week_low', 'prev_week_close', 'prev_week_complete',
    }
    for tf in (15, 60, 240):
        required.update({f'last_{tf}m_bucket_end', f'last_{tf}m_open', f'last_{tf}m_high',
                         f'last_{tf}m_low', f'last_{tf}m_close'})
    missing = sorted(required - set(snapshots.columns))
    if missing:
        raise ValueError(f'snapshots missing required columns: {missing}')
    out = snapshots.copy()
    if out.duplicated(['trading_date', 'window']).any():
        raise ValueError('duplicate trading_date/window snapshot')
    # Retain the legacy Asia bucket for research coverage; candidate evaluation blocks it.
    valid_windows = {'asia_0800_0930', 'ny_am_0930_1100'}
    invalid_windows = sorted(set(out['window'].dropna()) - valid_windows)
    if invalid_windows:
        raise ValueError(f'unsupported strategy windows: {invalid_windows}')
    def parse_aware(values: pd.Series, field: str, *, allow_missing: bool) -> pd.Series:
        parsed = []
        for value in values:
            if pd.isna(value):
                if allow_missing:
                    parsed.append(pd.NaT)
                    continue
                raise ValueError(f'{field} cannot be missing')
            stamp = pd.Timestamp(value)
            if stamp.tzinfo is None:
                raise ValueError(f'{field} must contain timezone-aware timestamps')
            parsed.append(stamp.tz_convert('UTC'))
        return pd.Series(parsed, index=values.index, dtype='datetime64[ns, UTC]')

    cutoff = parse_aware(out['context_available_at'], 'context_available_at', allow_missing=False)
    missing_by_row: list[list[str]] = []
    for tf in (15, 60, 240):
        col = f'last_{tf}m_bucket_end'
        end = parse_aware(out[col], col, allow_missing=True)
        if (end.notna() & (end > cutoff)).any():
            raise ValueError(f'future HTF data leakage detected in {col}')
    for idx, row in out.iterrows():
        absent = []
        if pd.isna(row['prev_day_complete']) or not bool(row['prev_day_complete']):
            absent.append('previous_day_context')
        if pd.isna(row['prev_week_complete']) or not bool(row['prev_week_complete']):
            absent.append('previous_week_context')
        for tf in (15, 60, 240):
            if pd.isna(row[f'last_{tf}m_bucket_end']):
                absent.append(f'last_{tf}m_context')
        missing_by_row.append(absent)
    out['prewindow_context_missing_fields'] = [json.dumps(x) for x in missing_by_row]
    out['prewindow_context_status'] = ['incomplete' if x else 'complete' for x in missing_by_row]
    out['daily_bias_direction'] = pd.Series([pd.NA] * len(out), index=out.index, dtype='Int64')
    out['trade_direction'] = pd.Series([pd.NA] * len(out), index=out.index, dtype='Int64')
    for field in BOOL_FIELDS:
        out[field] = pd.Series([pd.NA] * len(out), index=out.index, dtype='boolean')
    out['trades_taken_this_window'] = 0
    out['risk_percent'] = 0.5
    out['review_status'] = 'awaiting_manual_annotation'
    out['review_fields_pending'] = json.dumps(list(REVIEW_FIELDS))
    out['source_specification'] = (
        'Fede official 2026-08-27 strategy; IFVG body/wick unresolved; '
        'Day-28 detector is a historical 2025 research proxy only'
    )
    return out.sort_values(['trading_date', 'window']).reset_index(drop=True)


def attach_event_time_htf_context(
    events: pd.DataFrame, htf_frames: dict[int, pd.DataFrame]
) -> pd.DataFrame:
    """Attach last complete 15m/1h/4h bars available at each IFVG close.

    Bars whose bucket_end is after the IFVG event timestamp are never selected.
    This supplements, but does not replace, the pre-window snapshot and does not
    automatically classify Daily Bias or HTF clarity.
    """
    if 'ifvg_available_at' not in events or 'trading_date' not in events:
        raise ValueError('events need trading_date and ifvg_available_at')
    out = events.copy()
    event_times = []
    for value in out['ifvg_available_at']:
        stamp = pd.Timestamp(value)
        if stamp.tzinfo is None:
            raise ValueError('ifvg_available_at must be timezone-aware')
        event_times.append(stamp.tz_convert('UTC'))
    out['_event_time_utc'] = event_times
    for timeframe in (15, 60, 240):
        if timeframe not in htf_frames:
            raise ValueError(f'missing {timeframe}m HTF frame')
        frame = htf_frames[timeframe].copy()
        required = {'trading_date', 'bucket_end', 'complete', 'open', 'high', 'low', 'close'}
        missing = sorted(required - set(frame.columns))
        if missing:
            raise ValueError(f'{timeframe}m HTF frame missing columns: {missing}')
        parsed_ends = []
        for value in frame['bucket_end']:
            if pd.isna(value):
                parsed_ends.append(pd.NaT)
                continue
            stamp = pd.Timestamp(value)
            if stamp.tzinfo is None:
                raise ValueError(f'{timeframe}m bucket_end must be timezone-aware')
            parsed_ends.append(stamp.tz_convert('UTC'))
        frame['_bucket_end_utc'] = parsed_ends
        frame['trading_date'] = frame['trading_date'].astype(str)
        frame = frame.loc[frame['complete'].fillna(False).astype(bool) & frame['_bucket_end_utc'].notna()]
        grouped = {str(day): group.sort_values('_bucket_end_utc')
                   for day, group in frame.groupby('trading_date', sort=False)}
        prefix = f'event_last_{timeframe}m'
        values = {col: [] for col in ('timestamp', 'bucket_end', 'open', 'high', 'low', 'close', 'volume')}
        for _, event in out.iterrows():
            group = grouped.get(str(event['trading_date']))
            if group is None:
                selected = None
            else:
                eligible = group.loc[group['_bucket_end_utc'] <= event['_event_time_utc']]
                selected = None if eligible.empty else eligible.iloc[-1]
            for col in values:
                values[col].append(None if selected is None or col not in selected.index else selected[col])
        for col, items in values.items():
            out[f'{prefix}_{col}'] = items
        selected_ends = pd.to_datetime(out[f'{prefix}_bucket_end'], utc=True, errors='coerce')
        if (selected_ends.notna() & (selected_ends > out['_event_time_utc'])).any():
            raise ValueError(f'future event-time HTF leakage detected for {timeframe}m')
    missing_fields = []
    for _, row in out.iterrows():
        absent = [f'event_last_{tf}m_context' for tf in (15, 60, 240)
                  if pd.isna(row[f'event_last_{tf}m_bucket_end'])]
        missing_fields.append(absent)
    out['event_time_context_missing_fields'] = [json.dumps(x) for x in missing_fields]
    out['event_time_context_status'] = ['incomplete' if x else 'complete' for x in missing_fields]
    return out.drop(columns='_event_time_utc')


def build_event_review_manifest(
    matches_by_timeframe: dict[int, pd.DataFrame], snapshots: pd.DataFrame,
    htf_frames: dict[int, pd.DataFrame] | None = None,
) -> pd.DataFrame:
    """Attach source-available pre-window context to strict sweep/IFVG candidates.

    Structural events are labeled as candidates only. Target levels are explicitly
    proxies; all discretionary strategy labels remain null for chart review.
    """
    if not matches_by_timeframe:
        raise ValueError('at least one timeframe match frame is required')
    context = build_candidate_review_manifest(snapshots)
    context_cols = [
        'trading_date', 'window', 'context_available_at',
        'prev_day_high', 'prev_day_low', 'prev_day_close', 'prev_day_complete',
        'prev_week_high', 'prev_week_low', 'prev_week_close', 'prev_week_complete',
        'last_15m_bucket_end', 'last_15m_open', 'last_15m_high', 'last_15m_low', 'last_15m_close',
        'last_60m_bucket_end', 'last_60m_open', 'last_60m_high', 'last_60m_low', 'last_60m_close',
        'last_240m_bucket_end', 'last_240m_open', 'last_240m_high', 'last_240m_low', 'last_240m_close',
        'prewindow_context_missing_fields', 'prewindow_context_status',
    ]
    event_frames = []
    for timeframe, frame in sorted(matches_by_timeframe.items()):
        if timeframe not in (1, 5, 15):
            raise ValueError(f'unsupported candidate timeframe: {timeframe}')
        if frame.empty:
            continue
        required = {
            'trading_date', 'window', 'level_name', 'level_price', 'sweep_direction',
            'sweep_available_at', 'ifvg_available_at', 'ifvg_timeframe_minutes',
            'same_bar_close', 'minutes_after_sweep', 'inversion_close',
            'candidate_target_name', 'candidate_target_price', 'fvg_path_count',
            'fvg_path_count_untouched', 'fvg_path_count_not_fully_filled',
            'exactly_one_untouched_fvg_on_path', 'exactly_one_not_fully_filled_fvg_on_path',
        }
        missing = sorted(required - set(frame.columns))
        if missing:
            raise ValueError(f'{timeframe}m match frame missing columns: {missing}')
        copy = frame.copy()
        copy['trading_date'] = copy['trading_date'].astype(str)
        copy['candidate_timeframe_minutes'] = int(timeframe)
        if not (pd.to_numeric(copy['ifvg_timeframe_minutes'], errors='coerce') == timeframe).all():
            raise ValueError(f'{timeframe}m frame contains mismatched IFVG timeframe')
        if copy['same_bar_close'].astype(bool).any():
            raise ValueError('same-close ambiguous pairs cannot enter event review manifest')
        if not (pd.to_numeric(copy['minutes_after_sweep'], errors='coerce') > 0).all():
            raise ValueError('IFVG must be available strictly after the sweep close')
        sweep_at = []
        ifvg_at = []
        for value in copy['sweep_available_at']:
            stamp = pd.Timestamp(value)
            if stamp.tzinfo is None:
                raise ValueError('sweep_available_at must be timezone-aware')
            sweep_at.append(stamp.tz_convert('UTC'))
        for value in copy['ifvg_available_at']:
            stamp = pd.Timestamp(value)
            if stamp.tzinfo is None:
                raise ValueError('ifvg_available_at must be timezone-aware')
            ifvg_at.append(stamp.tz_convert('UTC'))
        copy['_sweep_utc'] = sweep_at
        copy['_ifvg_utc'] = ifvg_at
        if not (copy['_ifvg_utc'] > copy['_sweep_utc']).all():
            raise ValueError('IFVG timestamp must be strictly later than sweep timestamp')
        elapsed = (copy['_ifvg_utc'] - copy['_sweep_utc']).dt.total_seconds() / 60.0
        declared_elapsed = pd.to_numeric(copy['minutes_after_sweep'], errors='coerce')
        if not (elapsed.sub(declared_elapsed).abs() <= 1e-9).all():
            raise ValueError('minutes_after_sweep does not match event timestamps')
        target = pd.to_numeric(copy['candidate_target_price'], errors='coerce')
        inversion = pd.to_numeric(copy['inversion_close'], errors='coerce')
        direction = pd.to_numeric(copy['sweep_direction'], errors='coerce')
        valid_direction = direction.isin((-1, 1))
        if not valid_direction.all():
            raise ValueError('sweep_direction must be -1 or +1')
        target_valid = target.notna() & inversion.notna()
        if not target_valid.all():
            raise ValueError('candidate target proxy and inversion close must be present')
        wrong_side = ((direction > 0) & (target <= inversion)) | ((direction < 0) & (target >= inversion))
        if wrong_side.any():
            raise ValueError('candidate target proxy is not beyond inversion close in trade direction')
        copy['structural_sweep_candidate'] = True
        copy['strictly_later_ifvg_detected'] = True
        copy['candidate_target_is_proxy'] = True
        copy['structural_ifvg_direction'] = direction.astype('int64')
        copy['visual_review_priority'] = 'standard_review'
        priority_two = copy['exactly_one_not_fully_filled_fvg_on_path'].fillna(False)
        priority_one = copy['exactly_one_untouched_fvg_on_path'].fillna(False)
        copy.loc[priority_two, 'visual_review_priority'] = 'priority_2_single_not_fully_filled_geometric_zone'
        copy.loc[priority_one, 'visual_review_priority'] = 'priority_1_single_untouched_geometric_zone'
        event_frames.append(copy.drop(columns=['_sweep_utc', '_ifvg_utc']))
    if not event_frames:
        return pd.DataFrame()
    events = pd.concat(event_frames, ignore_index=True)
    events['event_id'] = events.apply(
        lambda row: f"{row['trading_date']}|{row['window']}|{row['level_name']}|{int(row['candidate_timeframe_minutes'])}m|{int(row['ifvg_inverted_index'])}",
        axis=1,
    )
    if events['event_id'].duplicated().any():
        raise ValueError('duplicate structural event id')
    joined = events.merge(context[context_cols], on=['trading_date', 'window'], how='left',
                          validate='many_to_one', indicator=True, suffixes=('', '_context'))
    if (joined['_merge'] != 'both').any():
        raise ValueError('candidate event has no matching pre-window context snapshot')
    joined = joined.drop(columns='_merge')
    cutoff = pd.to_datetime(joined['context_available_at'], utc=True)
    sweep_times = []
    for value in joined['sweep_available_at']:
        stamp = pd.Timestamp(value)
        if stamp.tzinfo is None:
            raise ValueError('sweep_available_at must be timezone-aware')
        sweep_times.append(stamp.tz_convert('UTC'))
    sweep_times = pd.Series(sweep_times, index=joined.index)
    if (sweep_times < cutoff).any():
        raise ValueError('sweep candidate occurs before its strategy window context snapshot')
    if htf_frames is not None:
        joined = attach_event_time_htf_context(joined, htf_frames)
    joined['review_status'] = 'awaiting_visual_and_htf_review'
    joined['review_fields_pending'] = json.dumps(list(REVIEW_FIELDS))
    joined['daily_bias_direction'] = pd.Series([pd.NA] * len(joined), index=joined.index, dtype='Int64')
    joined['trade_direction'] = pd.Series([pd.NA] * len(joined), index=joined.index, dtype='Int64')
    for field in BOOL_FIELDS:
        joined[field] = pd.Series([pd.NA] * len(joined), index=joined.index, dtype='boolean')
    joined['trades_taken_this_window'] = 0
    joined['risk_percent'] = 0.5
    joined['source_specification'] = (
        'Fede official 2026-08-27 strategy; IFVG body/wick unresolved; '
        'Day-28 detector is a historical 2025 research proxy only'
    )
    return joined.sort_values(['trading_date', 'window', 'candidate_timeframe_minutes', 'sweep_available_at']).reset_index(drop=True)


def add_post_event_path_metrics(
    events: pd.DataFrame, one_minute_bars: pd.DataFrame
) -> pd.DataFrame:
    """Measure post-IFVG price path, not a simulated trade or strategy return.

    Entry proxy is the IFVG inversion close already present in the structural
    candidate. Metrics begin at/after IFVG availability and end at the strategy
    window close. No stop, fill, slippage, commission or trade selection is assumed.
    """
    required_events = {'event_id', 'trading_date', 'window', 'ifvg_available_at',
                       'structural_ifvg_direction', 'inversion_close',
                       'candidate_target_price'}
    missing = sorted(required_events - set(events.columns))
    if missing:
        raise ValueError(f'events missing path metric fields: {missing}')
    required_bars = {'trading_date', 'timestamp_local', 'window', 'high', 'low', 'close'}
    missing = sorted(required_bars - set(one_minute_bars.columns))
    if missing:
        raise ValueError(f'one-minute bars missing path metric fields: {missing}')
    bars = one_minute_bars.copy()
    parsed = []
    for value in bars['timestamp_local']:
        stamp = pd.Timestamp(value)
        if stamp.tzinfo is None:
            raise ValueError('one-minute bar timestamps must be timezone-aware')
        parsed.append(stamp.tz_convert('UTC'))
    bars['_time_utc'] = parsed
    out = events.copy()
    metrics = []
    for _, event in out.iterrows():
        event_time = pd.Timestamp(event['ifvg_available_at'])
        if event_time.tzinfo is None:
            raise ValueError('IFVG availability timestamp must be timezone-aware')
        event_time = event_time.tz_convert('UTC')
        subset = bars.loc[
            (bars['trading_date'].astype(str) == str(event['trading_date']))
            & (bars['window'] == event['window'])
            & (bars['_time_utc'] >= event_time)
        ].sort_values('_time_utc')
        if subset.empty:
            metrics.append({'post_event_bar_count': 0, 'post_event_path_status': 'no_post_event_bars'})
            continue
        direction = int(event['structural_ifvg_direction'])
        entry = float(event['inversion_close'])
        target = float(event['candidate_target_price'])
        if direction not in (-1, 1):
            raise ValueError('structural_ifvg_direction must be -1 or +1')
        highs = pd.to_numeric(subset['high'], errors='raise')
        lows = pd.to_numeric(subset['low'], errors='raise')
        closes = pd.to_numeric(subset['close'], errors='raise')
        # In signed coordinates, positive movement follows the candidate direction.
        signed_low = (lows - entry) * direction
        signed_high = (highs - entry) * direction
        favorable_side = signed_high if direction == 1 else signed_low
        adverse_side = signed_low if direction == 1 else signed_high
        favorable_excursion = max(0.0, float(favorable_side.max()))
        adverse_excursion = max(0.0, float(-adverse_side.min()))
        target_mask = (highs >= target) if direction == 1 else (lows <= target)
        hit = bool(target_mask.any())
        first_hit = subset.loc[target_mask].iloc[0] if hit else None
        metrics.append({
            'post_event_bar_count': int(len(subset)),
            'post_event_path_status': 'measured_to_window_close',
            'entry_proxy_inversion_close': entry,
            'target_proxy_distance_points': abs(target - entry),
            'max_favorable_excursion_points': favorable_excursion,
            'max_adverse_excursion_points': adverse_excursion,
            'target_proxy_touched': hit,
            'first_target_proxy_touch_at': None if first_hit is None else first_hit['timestamp_local'],
            'last_post_event_close': float(closes.iloc[-1]),
            'last_close_signed_points_from_entry_proxy': float((closes.iloc[-1] - entry) * direction),
            'path_metric_caveat': 'not_a_trade_no_stop_no_fills_no_costs',
        })
    metric_frame = pd.DataFrame(metrics, index=out.index)
    return pd.concat([out, metric_frame], axis=1)


def summarize_post_event_paths(events: pd.DataFrame) -> dict[str, Any]:
    """Summarize price-path diagnostics; never label them win rate or PnL."""
    measured = events.loc[events['post_event_path_status'] == 'measured_to_window_close']
    if measured.empty:
        return {'status': 'no_measurable_post_event_paths', 'candidate_count': int(len(events))}
    return {
        'status': 'descriptive_price_path_only_not_backtest',
        'candidate_count': int(len(events)),
        'measured_paths': int(len(measured)),
        'target_proxy_touched_paths': int(measured['target_proxy_touched'].fillna(False).sum()),
        'target_proxy_touch_fraction_not_win_rate': float(measured['target_proxy_touched'].fillna(False).mean()),
        'median_max_favorable_excursion_points': float(measured['max_favorable_excursion_points'].median()),
        'median_max_adverse_excursion_points': float(measured['max_adverse_excursion_points'].median()),
        'limitations': [
            'entry is the IFVG inversion close proxy, not an executable fill',
            'target is a prior-day/prior-week level proxy, not a confirmed Fede target',
            'no stop, R multiple, fees, slippage, spread, queue position or trade selection',
            'overlapping candidates may describe the same market move',
        ],
    }


def summarize_event_manifest(manifest: pd.DataFrame) -> dict[str, Any]:
    """Summarize structural candidates without treating them as trades."""
    if manifest.empty:
        return {'status': 'no_structural_candidates', 'rows': 0, 'automated_trade_signals': 0}
    return {
        'status': 'structural_event_review_only_no_signals_or_backtest',
        'rows': int(len(manifest)),
        'unique_trading_dates': int(manifest['trading_date'].nunique()),
        'candidate_timeframes': {str(k): int(v) for k, v in manifest['candidate_timeframe_minutes'].value_counts().sort_index().items()},
        'windows': {str(k): int(v) for k, v in manifest['window'].value_counts().sort_index().items()},
        'candidate_target_proxy_present': int(manifest['candidate_target_price'].notna().sum()),
        'prewindow_context_complete': int((manifest['prewindow_context_status'] == 'complete').sum()),
        'prewindow_context_incomplete': int((manifest['prewindow_context_status'] == 'incomplete').sum()),
        'event_time_htf_context_complete': int((manifest['event_time_context_status'] == 'complete').sum()) if 'event_time_context_status' in manifest else None,
        'event_time_htf_context_incomplete': int((manifest['event_time_context_status'] == 'incomplete').sum()) if 'event_time_context_status' in manifest else None,
        'daily_bias_labels_missing': int(manifest['daily_bias_direction'].isna().sum()),
        'visual_single_clear_fvg_labels_missing': int(manifest['single_clear_fvg_on_path'].isna().sum()),
        'model_labels_missing': int(manifest['manipulation_opportunity_present'].isna().sum()),
        'automated_trade_signals': 0,
        'priority_for_chart_review': int((manifest['visual_review_priority'] != 'standard_review').sum()),
        'visual_review_priority_counts': {str(k): int(v) for k, v in manifest['visual_review_priority'].value_counts().sort_index().items()},
        'limitations': [
            'sweep and IFVG are structural candidates, not validated entries',
            'target is a prior-day/prior-week level proxy, not a confirmed liquidity objective',
            'Daily Bias, POI relevance, day quality and visual FVG clarity remain unannotated',
            'third 2026 model remains source-underdefined',
        ],
    }


def summarize_candidate_manifest(manifest: pd.DataFrame) -> dict[str, Any]:
    """Summarize coverage and explicit unknowns; counts are not trade statistics."""
    return {
        'status': 'review_manifest_only_no_signals_or_backtest',
        'rows': int(len(manifest)),
        'unique_trading_dates': int(manifest['trading_date'].nunique()),
        'windows': {str(k): int(v) for k, v in manifest['window'].value_counts().sort_index().items()},
        'complete_prewindow_context_rows': int((manifest['prewindow_context_status'] == 'complete').sum()),
        'incomplete_prewindow_context_rows': int((manifest['prewindow_context_status'] == 'incomplete').sum()),
        'manual_annotations_completed': 0,
        'automated_trade_signals': 0,
        'rules_not_inferred': [
            'Daily Bias direction and day suitability',
            'HTF clarity, external liquidity and POI relevance',
            'visually clear single FVG on path to target',
            'manipulation / continuation / pullback opportunity labels',
            'the complete third 2026 model definition',
        ],
    }



def main() -> None:
    root = Path(__file__).resolve().parent
    derived = root / 'data' / 'derived' / 'fede_full_session'
    reports = root / 'reports'
    reports.mkdir(parents=True, exist_ok=True)
    snapshots = pd.read_parquet(derived / 'MNQ_htf_snapshots.parquet')
    manifest = build_candidate_review_manifest(snapshots)
    parquet_path = derived / 'MNQ_B2026_candidate_review_manifest.parquet'
    csv_path = reports / 'fede_b2026_candidate_review_manifest_132.csv'
    json_path = reports / 'fede_b2026_candidate_readiness_132.json'
    manifest.to_parquet(parquet_path, index=False)
    manifest.to_csv(csv_path, index=False)
    summary = summarize_candidate_manifest(manifest)
    missing_counts: dict[str, int] = {}
    for raw in manifest['prewindow_context_missing_fields']:
        for field in json.loads(raw):
            missing_counts[field] = missing_counts.get(field, 0) + 1
    summary['prewindow_context_missing_field_counts'] = missing_counts
    summary['all_strategy_annotation_fields_null'] = bool(
        manifest['daily_bias_direction'].isna().all()
        and manifest['trade_direction'].isna().all()
        and all(manifest[field].isna().all() for field in BOOL_FIELDS)
    )
    summary['outputs'] = [
        str(parquet_path.relative_to(root)),
        str(csv_path.relative_to(root)),
        str(json_path.relative_to(root)),
    ]
    matches = {
        tf: pd.read_parquet(derived / f'MNQ_sweep_ifvg_matches_{tf}m.parquet')
        for tf in (1, 5, 15)
    }
    htf_frames = {tf: pd.read_parquet(derived / f'MNQ_{tf}m.parquet') for tf in (15, 60, 240)}
    event_manifest = build_event_review_manifest(matches, snapshots, htf_frames)
    event_parquet = derived / 'MNQ_B2026_event_review_candidates.parquet'
    event_csv = reports / 'fede_b2026_event_review_candidates_132.csv'
    event_json = reports / 'fede_b2026_event_review_candidates_132.json'
    event_manifest.to_parquet(event_parquet, index=False)
    event_manifest.to_csv(event_csv, index=False)
    event_summary = summarize_event_manifest(event_manifest)
    one_minute = pd.read_parquet(derived / 'MNQ_2026_window_bars.parquet')
    path_manifest = add_post_event_path_metrics(event_manifest, one_minute)
    path_csv = reports / 'fede_b2026_post_event_path_diagnostics_132.csv'
    path_manifest.to_csv(path_csv, index=False)
    path_summary = summarize_post_event_paths(path_manifest)
    path_summary['outputs'] = [str(path_csv.relative_to(root))]
    path_json = reports / 'fede_b2026_post_event_path_diagnostics_132.json'
    path_json.write_text(json.dumps(path_summary, indent=2), encoding='utf-8')
    event_summary['post_event_path_diagnostics'] = path_summary
    event_summary['outputs'] = [str(event_parquet.relative_to(root)), str(event_csv.relative_to(root))]
    event_json.write_text(json.dumps(event_summary, indent=2), encoding='utf-8')
    summary['event_review_candidates'] = event_summary
    json_path.write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
