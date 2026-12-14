"""Source-traceable IFVG geometry for Fede's historical Day-28 lesson.

This module detects three-candle FVG zones and their first strict body-close inversion.
That body-close rule is supported by the historical Day-28 / 2025 material. The
definitive-2026 video says an FVG is invalidated and used as an IFVG trigger, but the
reviewed passage does not specify body-close versus wick-only invalidation. Therefore
this detector is a versioned historical component and an engineering candidate proxy
when used in B-2026; it is not a confirmed definitive-2026 invalidation rule.

The module deliberately does not infer liquidity targets, swing importance,
higher-timeframe bias, or whether an FVG is visually clear.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import heapq
from math import isfinite
from typing import Iterable, Mapping, Any

IFVG_RULE_SOURCE_VERSION = "Fede Bootcamp Day 28 / historical 2025"
IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026 = False
IFVG_RULE_STATUS_FOR_DEFINITIVE_2026 = "unresolved_body_vs_wick"
IFVG_DEFINITIVE_2026_SOURCE_ID = "definitive_2026_strategy"
IFVG_DEFINITIVE_2026_SOURCE_MEDIA_FILE = "definitive_2026_strategy.f140.m4a"
IFVG_DEFINITIVE_2026_SOURCE_MEDIA_TYPE = "audio"
IFVG_DEFINITIVE_2026_SOURCE_DURATION_SECONDS = 1345.944671
IFVG_DEFINITIVE_2026_REVIEWED_TIMECODES = (
    "14:32-15:00",
    "15:30-15:40",
    "16:21-16:30",
    "17:35-17:40",
    "19:40-19:50",
)
# Descript composition is audio-only; separately retained source-video frames exist.
IFVG_DEFINITIVE_2026_VISUAL_EVIDENCE_AVAILABLE = True
IFVG_DEFINITIVE_2026_VISUAL_EVIDENCE_MANIFEST = "reports/fede_definitive_2026_primary_visual_evidence_2026-12-05/manifest.json"
IFVG_DEFINITIVE_2026_VISUAL_RULE_ADJUDICATED = False
IFVG_HISTORICAL_DAY28_RULE_TYPE = "body_close_beyond_fvg"
IFVG_HISTORICAL_DAY28_RULE_TIMECODES = (
    "02:44.640-02:49.229",
    "12:03.639-12:10.230",
    "13:09.720-13:19.829",
)
IFVG_HISTORICAL_DAY28_RULE_HUMAN_VERIFIED = False
IFVG_HISTORICAL_DAY28_ASR_AMBIGUITY_TIMECODE = "13:19.839-13:24.360"


@dataclass(frozen=True)
class FVG:
    created_index: int
    direction: int  # +1 bullish FVG, -1 bearish FVG
    lower: float
    upper: float
    timeframe_minutes: int | None = None


@dataclass(frozen=True)
class IFVGEvent:
    created_index: int
    inverted_index: int
    original_direction: int
    signal_direction: int  # -1 bearish inversion, +1 bullish inversion
    lower: float
    upper: float


def _value(bar: Mapping[str, Any], short: str, long: str) -> float:
    if short in bar:
        value = float(bar[short])
    elif long in bar:
        value = float(bar[long])
    else:
        raise ValueError(f"bar missing {short}/{long}")
    if not isfinite(value):
        raise ValueError(f"bar field {short}/{long} must be finite")
    return value


def _ohlc(bar: Mapping[str, Any]) -> tuple[float, float, float, float]:
    o = _value(bar, 'o', 'open')
    h = _value(bar, 'h', 'high')
    l = _value(bar, 'l', 'low')
    c = _value(bar, 'c', 'close')
    if h < max(o, c) or l > min(o, c) or h < l:
        raise ValueError('invalid OHLC relationship')
    return o, h, l, c


def _timestamp(bar: Mapping[str, Any]) -> datetime | None:
    value = bar.get('timestamp', bar.get('t'))
    if value is None:
        return None
    if not isinstance(value, datetime):
        if hasattr(value, 'to_pydatetime'):
            value = value.to_pydatetime()
        else:
            raise TypeError('timestamp must be a datetime when continuity is checked')
    return value


def _consecutive_triplet(bars: list[Mapping[str, Any]], index: int, timeframe_minutes: int) -> bool:
    expected = timedelta(minutes=timeframe_minutes)
    times = [_timestamp(bars[j]) for j in (index - 2, index - 1, index)]
    if any(value is None for value in times):
        raise ValueError('timeframe continuity requires timestamps on every bar')
    if any(value.tzinfo is None or value.utcoffset() is None for value in times):
        raise ValueError('timeframe continuity requires timezone-aware timestamps')
    # Compare elapsed time, not wall-clock time. ZoneInfo datetimes sharing the
    # same tzinfo object can subtract as wall time across DST transitions.
    utc_times = [value.astimezone(timezone.utc) for value in times]
    return utc_times[1] - utc_times[0] == expected and utc_times[2] - utc_times[1] == expected


def detect_fvgs(
    bars: Iterable[Mapping[str, Any]], timeframe_minutes: int | None = None
) -> list[FVG]:
    """Detect non-overlapping three-candle FVGs; optionally enforce time continuity."""
    rows = list(bars)
    if timeframe_minutes is not None and timeframe_minutes <= 0:
        raise ValueError('timeframe_minutes must be positive')
    parsed = [_ohlc(row) for row in rows]
    result: list[FVG] = []
    for index in range(2, len(rows)):
        if timeframe_minutes is not None and not _consecutive_triplet(rows, index, timeframe_minutes):
            continue
        _, first_high, first_low, _ = parsed[index - 2]
        _, _, _, _ = parsed[index - 1]
        _, third_high, third_low, _ = parsed[index]
        if first_high < third_low:
            result.append(FVG(index, 1, first_high, third_low, timeframe_minutes))
        elif third_high < first_low:
            result.append(FVG(index, -1, third_high, first_low, timeframe_minutes))
    return result


def detect_ifvg_events(
    bars: Iterable[Mapping[str, Any]], timeframe_minutes: int | None = None
) -> list[IFVGEvent]:
    """Return the first strict body-close inversion of each FVG in O(n log n).

    Two heaps track active bullish and bearish gaps. This avoids scanning every
    future candle for every FVG, which becomes quadratic on full-session history.
    """
    rows = list(bars)
    if timeframe_minutes is not None and timeframe_minutes <= 0:
        raise ValueError('timeframe_minutes must be positive')
    parsed = [_ohlc(row) for row in rows]
    bullish_active: list[tuple[float, int, FVG]] = []  # largest lower edge first
    bearish_active: list[tuple[float, int, FVG]] = []  # smallest upper edge first
    events: list[IFVGEvent] = []
    for index, (_, _, _, close) in enumerate(parsed):
        # Only gaps created on earlier bars are eligible for inversion.
        while bullish_active and -bullish_active[0][0] > close:
            _, _, fvg = heapq.heappop(bullish_active)
            events.append(IFVGEvent(fvg.created_index, index, 1, -1, fvg.lower, fvg.upper))
        while bearish_active and bearish_active[0][0] < close:
            _, _, fvg = heapq.heappop(bearish_active)
            events.append(IFVGEvent(fvg.created_index, index, -1, 1, fvg.lower, fvg.upper))
        if index < 2:
            continue
        if timeframe_minutes is not None and not _consecutive_triplet(rows, index, timeframe_minutes):
            continue
        _, first_high, first_low, _ = parsed[index - 2]
        _, _, _, _ = parsed[index - 1]
        _, third_high, third_low, _ = parsed[index]
        if first_high < third_low:
            fvg = FVG(index, 1, first_high, third_low, timeframe_minutes)
            heapq.heappush(bullish_active, (-fvg.lower, index, fvg))
        elif third_high < first_low:
            fvg = FVG(index, -1, third_high, first_low, timeframe_minutes)
            heapq.heappush(bearish_active, (fvg.upper, index, fvg))
    return sorted(events, key=lambda event: (event.inverted_index, event.created_index))


def selected_crossing_indices(rows, gap):
    """Shared completed-bar comparison for an explicitly selected FVG.

    Prices must use a common unit. No chronology inference within a bar;
    no profile, eligibility, or source acceptance implied. The caller owns
    prefix alignment and provenance. Formation itself cannot invert its gap.
    """
    if type(gap.direction) is not int or gap.direction not in (-1, 1) or not 2 <= gap.created_index < len(rows) or not gap.lower < gap.upper:
        raise ValueError("Invalid selected gap")
    side = -gap.direction
    edge = gap.upper if side == 1 else gap.lower
    mid = gap.lower + gap.upper
    first = dict(wick_far=None, midpoint_close=None, far_close=None,
                 midpoint_directional_body=None, far_directional_body=None,
                 midpoint_equal=None, far_equal=None)
    for j in range(gap.created_index + 1, len(rows)):
        o, h, l, c = _ohlc(rows[j])
        w = h if side == 1 else l
        m = side * (2*c-mid)
        f = side * (c-edge)
        body = side * (c-o) > 0
        checks = dict(wick_far=side*(w-edge)>0, midpoint_close=m>0, far_close=f>0,
                      midpoint_directional_body=m>0 and body, far_directional_body=f>0 and body,
                      midpoint_equal=m==0, far_equal=f==0)
        for k, hit in checks.items():
            if hit and first[k] is None:
                first[k] = j
    return first


def fvgs_on_path(
    fvgs: Iterable[FVG], current_price: float, liquidity_target: float, *, as_of_index: int
) -> list[FVG]:
    """Return zones intersecting the open price segment toward the supplied target.

    Only FVGs already created at or before `as_of_index` are considered, preventing
    future gaps from leaking into a historical decision. The caller must still
    provide only zones considered active at that time.

    This counts geometric intersections only. It does not decide whether a gap is
    visually clear, relevant, unmitigated, or the correct POI for the strategy.
    """
    if isinstance(as_of_index, bool) or not isinstance(as_of_index, int) or as_of_index < 0:
        raise ValueError('as_of_index must be a non-negative integer')
    current_price = float(current_price)
    liquidity_target = float(liquidity_target)
    if not isfinite(current_price) or not isfinite(liquidity_target):
        raise ValueError('prices must be finite')
    if current_price == liquidity_target:
        return []
    path_low, path_high = sorted((current_price, liquidity_target))
    return [
        fvg for fvg in fvgs
        if fvg.created_index <= as_of_index and fvg.lower < path_high and fvg.upper > path_low
    ]


def has_single_fvg_on_path(
    fvgs: Iterable[FVG], current_price: float, liquidity_target: float, *, as_of_index: int
) -> bool:
    """Mechanical count gate only; visual clarity must be reviewed separately."""
    return len(fvgs_on_path(fvgs, current_price, liquidity_target, as_of_index=as_of_index)) == 1


def fvg_mitigation_status(
    fvg: FVG, bars: Iterable[Mapping[str, Any]], *, as_of_index: int
) -> dict[str, Any]:
    """Report whether a gap was touched or fully filled by a causal cutoff.

    Touch means a later bar range intersects any part of the gap. Full fill means
    price reaches the far edge: low <= lower for bullish gaps, high >= upper for
    bearish gaps. These are explicit engineering definitions, not source-verified
    definitions of Fede's phrase "clear FVG".
    """
    rows = list(bars)
    if isinstance(as_of_index, bool) or not isinstance(as_of_index, int) or as_of_index < 0:
        raise ValueError('as_of_index must be a non-negative integer')
    if as_of_index >= len(rows):
        raise ValueError('as_of_index must refer to an existing bar')
    if fvg.created_index < 0 or fvg.created_index >= len(rows):
        raise ValueError('FVG created_index must refer to an existing bar')
    if fvg.created_index > as_of_index:
        return {'known_at_asof': False, 'touched': False, 'fully_filled': False,
                'first_touch_index': None, 'first_full_fill_index': None}
    touched_at = None
    filled_at = None
    for index in range(fvg.created_index + 1, as_of_index + 1):
        _, high, low, _ = _ohlc(rows[index])
        intersects = high >= fvg.lower and low <= fvg.upper
        if intersects and touched_at is None:
            touched_at = index
        fully_filled = (low <= fvg.lower) if fvg.direction > 0 else (high >= fvg.upper)
        if fully_filled and filled_at is None:
            filled_at = index
            break
    return {
        'known_at_asof': True,
        'touched': touched_at is not None,
        'fully_filled': filled_at is not None,
        'first_touch_index': touched_at,
        'first_full_fill_index': filled_at,
    }
