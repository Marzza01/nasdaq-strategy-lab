"""Chronology-only check for a matched one-minute execution tape."""
from datetime import timedelta
from decimal import Decimal


def review_minute(*, trades, start, level, side, expected_ohlc):
    """Use preserved source order; inputs must already match the dated contract.

    Trades are (UTC execution timestamp, exact price) pairs. A tape that
    starts outside does not establish when the initial penetration started.
    An intrabar return and a close inside are separate observations.
    """
    def utc(value):
        return value.utcoffset() == timedelta(0)

    def price(value):
        result = Decimal(str(value))
        if not result.is_finite() or result <= 0:
            raise ValueError("prices must be finite and positive")
        return result

    if side not in {"high", "low"}:
        raise ValueError("side must be high or low")
    if not utc(start) or start.second or start.microsecond:
        raise ValueError("start must be an aligned UTC minute")
    end = start + timedelta(minutes=1)
    level = price(level)
    expected = tuple(map(price, expected_ohlc))
    if len(expected) != 4:
        raise ValueError("expected OHLC must contain four prices")
    before = None
    penetration = reclaim = None
    prices = []
    for stamp, raw_price in trades:
        if not utc(stamp) or not start <= stamp < end:
            raise ValueError("trade outside UTC minute")
        if before is not None and stamp < before:
            raise ValueError("out-of-order execution timestamps")
        before = stamp
        current = price(raw_price)
        distance = current - level if side == "high" else level - current
        if prices:
            preceding = prices[-1] - level if side == "high" else level - prices[-1]
            if penetration is None and preceding <= 0 < distance:
                penetration = stamp
            elif penetration is not None and reclaim is None and distance < 0:
                reclaim = stamp
        prices.append(current)
    if not prices or (prices[0], max(prices), min(prices), prices[-1]) != expected:
        raise ValueError("execution tape does not reconcile to expected OHLC")
    inside = prices[-1] < level if side == "high" else prices[-1] > level
    return {
        "penetration": penetration,
        "first_return_inside": reclaim,
        "close_inside": inside,
        "close_confirmed_at": end if reclaim is not None and inside else None,
        "manual_model_adjudication": False,
        "trade_signal": False,
    }
