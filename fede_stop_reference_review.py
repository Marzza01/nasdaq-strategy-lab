"""Review a declared structural stop against completed bars; never infer a fill."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from fede_reference_geometry import scan_reference


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                             separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()


def clock(value):
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("Aware timestamp required")
    return value.astimezone(timezone.utc)


def review(*, bars, cut, side, cadence_seconds, reference_id, reference_ticks,
           reference_available_at, selected_at, entry_ticks, buffer_ticks, stop_ticks):
    """All prices in exact ticks; clocks declare availability, not authenticated knowledge."""
    if type(side) is not int or side not in (-1, 1):
        raise ValueError("Explicit direction required")
    if type(cadence_seconds) is not int or cadence_seconds not in (30, 60):
        raise ValueError("Explicit 30s or 60s cadence required")
    if not isinstance(reference_id, str) or not reference_id.strip():
        raise ValueError("Explicit reference identity required")
    if any(type(v) is not int or v <= 0 for v in (reference_ticks, entry_ticks, stop_ticks)):
        raise ValueError("Positive integer prices required")
    if type(buffer_ticks) is not int or buffer_ticks < 0:
        raise ValueError("Nonnegative integer buffer required")
    if stop_ticks != reference_ticks-side*buffer_ticks or side*(entry_ticks-stop_ticks) <= 0:
        raise ValueError("Stop/reference/entry mismatch")
    if not isinstance(bars, list) or not 1 <= len(bars) <= 3000:
        raise ValueError("Bounded completed prefix required")
    step = timedelta(seconds=cadence_seconds)
    cut, known, selection = map(clock, (cut, reference_available_at, selected_at))
    origin = clock(bars[0]["timestamp"])
    if not origin <= known <= selection <= cut or any((t-origin) % step for t in (known, selection, cut)):
        raise ValueError("Reference or selection clock outside aligned prefix")
    if origin + len(bars)*step != cut or origin.microsecond or origin.second % cadence_seconds:
        raise ValueError("Completed prefix cutoff mismatch")
    data = []
    for i, b in enumerate(bars):
        if set(b) != {"timestamp", "open", "high", "low", "close"} or clock(b["timestamp"]) != origin+i*step:
            raise ValueError("Contiguous exact bars required")
        row = {k:b[k] for k in ("open", "high", "low", "close")}
        if any(type(v) is not int or v <= 0 for v in row.values()) or not row["low"] <= min(row["open"],row["close"]) <= max(row["open"],row["close"]) <= row["high"]:
            raise ValueError("Invalid exact OHLC")
        data.append(row)
    start, n = (known-origin)//step, (selection-origin)//step
    fields = {"first_threshold_at":"far", "first_contact_at":"overlap",
              "first_strict_wick_at":"wick", "first_strict_close_at":"close"}
    observations = {}
    for name, price in (("reference",reference_ticks),("buffered_stop",stop_ticks)):
        prior = scan_reference(data[:n],start=start,lower=price,upper=price,direction=-side)
        full = scan_reference(data,start=start,lower=price,upper=price,direction=-side)
        events = {}
        for label, key in fields.items():
            i = full[key]
            if prior[key] != (i if i is not None and i <= n else None):
                raise ValueError("First observation history changed")
            relation = ("unobserved" if i is None else "before_selection" if i < n else "at_selection" if i == n else "after_selection")
            events[label] = dict(at=None if i is None else (origin+i*step).isoformat(),relation=relation,
                                 observed_by_selection=prior[key] is not None)
        observations[name] = dict(price_ticks=price,events=events)
    body = dict(format="fede_stop_reference_review/v1",reference_id=reference_id,side=side,
                origin=origin.isoformat(),cut=cut.isoformat(),reference_available_at=known.isoformat(),
                selected_at=selection.isoformat(),cadence_seconds=cadence_seconds,entry_ticks=entry_ticks,
                buffer_ticks=buffer_ticks,stop_ticks=stop_ticks,risk_distance_ticks=side*(entry_ticks-stop_ticks),
                prefix_sha256=digest(dict(origin=origin.isoformat(),cadence_seconds=cadence_seconds,bars=data)),
                selection_prefix_sha256=digest(dict(origin=origin.isoformat(),cadence_seconds=cadence_seconds,bars=data[:n])),
                observations=observations,declared_clocks_authenticated=False,planned_entry_is_fill=False,
                source_stop_rule_confirmed=False,source_invalidation_rule_confirmed=False,
                stop_fill_confirmed=False,intrabar_order_resolved=False,execution_authorized=False)
    return dict(body,review_sha256=digest(body))
