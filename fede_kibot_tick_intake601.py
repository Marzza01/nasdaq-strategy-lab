"""Offline Kibot standard seconds-tick adapter for the Aug20 M3 NQU26 request.

No downloading, entitlement authentication, source assertions or execution.
The declared input uses original individual-contract prices, not continuous data.
"""
import csv
import re
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import contextmanager
from zoneinfo import ZoneInfo

from fede_nt_historical_tick_intake474 import audit as audit_last
from fede_2026_m3_subminute_intake import START, END, hash_file, quarter, vol

FORMATS = {"trade": 4, "trade_bid_ask": 6}
ZONES = {"America/New_York", "UTC"}
FIELDS = {"symbol", "provider", "permission_ref", "delivery_ref", "timezone",
          "format", "input_sha256", "start", "end", "declared_rows", "unadjusted"}
STAMP = re.compile(r"[0-9]{2}/[0-9]{2}/[0-9]{4} [0-9]{2}:[0-9]{2}:[0-9]{2}")


def utc_second(date, time, zone):
    text = date + " " + time
    if not STAMP.fullmatch(text):
        raise ValueError("Expected standard Kibot seconds timestamp")
    naive = datetime.strptime(text, "%m/%d/%Y %H:%M:%S")
    # Reject DST ambiguity and nonexistent local wall-clock times.
    a = naive.replace(tzinfo=zone, fold=0)
    b = naive.replace(tzinfo=zone, fold=1)
    if a.utcoffset() != b.utcoffset():
        raise ValueError("Ambiguous or nonexistent local time")
    return a.astimezone(timezone.utc)


@contextmanager
def normalized_delivery(path, manifest):
    """Yield temporary UTC Last-format data, pinned to the original bytes."""
    if not isinstance(manifest, dict) or set(manifest) != FIELDS:
        raise ValueError("Exact Kibot delivery manifest required")
    if (manifest["provider"] != "Kibot" or manifest["symbol"] != "NQU26"
            or manifest["unadjusted"] is not True):
        raise ValueError("Require declared individual unadjusted NQU26 contract")
    if manifest["timezone"] not in ZONES or manifest["format"] not in FORMATS:
        raise ValueError("Explicit supported timezone and seconds format required")
    if manifest["start"] != START.isoformat() or manifest["end"] != END.isoformat():
        raise ValueError("Wrong M3 research window")
    if type(manifest["declared_rows"]) is not int or manifest["declared_rows"] <= 0:
        raise ValueError("Positive declared record count required")
    for k in ("permission_ref", "delivery_ref"):
        if not isinstance(manifest[k], str) or not manifest[k].strip():
            raise ValueError("Declared permission and delivery required")
    original = hash_file(path)
    if manifest["input_sha256"] != original:
        raise ValueError("Original file hash mismatch")
    zone = ZoneInfo(manifest["timezone"])
    count = 0
    with TemporaryDirectory(prefix="fede-kibot-") as tmp:
        normalized = Path(tmp) / "last.txt"
        with Path(path).open(encoding="utf-8-sig", newline="") as source, normalized.open(
            "w", encoding="utf-8", newline="\n"
        ) as target:
            for row in csv.reader(source, strict=True):
                if len(row) != FORMATS[manifest["format"]]:
                    raise ValueError("Wrong headerless Kibot tick layout")
                ts = utc_second(row[0], row[1], zone)
                quarter(row[2])
                vol(row[-1])
                # Quote columns are deliberately not used or certified.
                target.write(ts.strftime("%Y%m%d %H%M%S") + ";" + row[2] + ";" + row[-1] + "\n")
                count += 1
        if count != manifest["declared_rows"] or hash_file(path) != original:
            raise ValueError("Record count or original input changed")
        converted_hash = hash_file(normalized)
        converted = {
            "symbol": "NQU6", "provider": "Kibot",
            "permission_ref": manifest["permission_ref"],
            "delivery_ref": manifest["delivery_ref"],
            "clock_basis": "platform_tick_clock_unknown", "format": "second",
            "input_sha256": converted_hash, "start": manifest["start"],
            "end": manifest["end"], "declared_rows": count,
        }
        yield normalized, converted, original
        if hash_file(path) != original or hash_file(normalized) != converted_hash:
            raise ValueError("Input changed during audit")


def audit_result(result, manifest, original, converted_hash):
    if result["input_sha256"] != converted_hash:
        raise ValueError("Normalized input hash mismatch")
    return {
        **result, "format": "fede_kibot_tick_audit/v1",
        "provider_symbol": "NQU26", "provider_format": manifest["format"],
        "original_input_sha256": original, "normalized_input_sha256": converted_hash,
        "source_timezone_declared": manifest["timezone"], "unadjusted_declared": True,
        "quote_columns_used": False, "quote_quality_certified": False,
        "normalized_file_retained": False, "contract_mapping_authenticated": False,
        "delivery_authenticated": False, "source_contract_authenticated": False,
    }


def audit(path, manifest, baseline=None):
    """Review caller-declared NQU26 data; preserve source row order at ties."""
    with normalized_delivery(path, manifest) as (normalized, converted, original):
        result = audit_last(normalized, converted, baseline)
        return audit_result(result, manifest, original, converted["input_sha256"])
