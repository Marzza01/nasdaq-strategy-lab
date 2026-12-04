"""Offline intake and coverage gate for multi-day Fabio trade-print datasets.

This validates data provenance/shape only. It does not create strategy features,
signals, fills, P&L or a claim of order-flow edge.
"""
from __future__ import annotations
import hashlib
import json
import math
import re
from datetime import time
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parent
DEFAULT_DIR=ROOT/"data"/"sample"/"es-nq-tick-sample-2026-11-09"
REPORTS=ROOT/"reports"
OUT_JSON=REPORTS/"fabio_multiday_intake_2026-11-29.json"
OUT_CSV=REPORTS/"fabio_multiday_intake_2026-11-29.csv"
OUT_MD=ROOT/"FABIO_MULTIDAY_DATA_INTAKE_2026-11-29.md"
FILE_PATTERN=re.compile(r"^(NQ|ES)([A-Z0-9]+)_(\d{4}-\d{2}-\d{2})_ticks\.parquet$")
NY="America/New_York"
RTH_START=time(9,30)
RTH_END=time(16,0)
TICK_SIZE=0.25
EXPECTED_RTH_MINUTES=390
REQUIRED={"ts","price","volume","bid_sz","ask_sz","trade_count","symbol"}
SIZE_FIELDS=("volume","bid_sz","ask_sz","trade_count")


def validate_tick_file(path: Path) -> dict:
    match=FILE_PATTERN.fullmatch(path.name)
    if not match:
        raise ValueError(f"unrecognized dated-contract tick filename: {path.name}")
    instrument,contract,filename_date=match.groups()
    frame=pd.read_parquet(path)
    missing=REQUIRED-set(frame.columns)
    if missing:
        raise ValueError(f"{path.name} missing fields: {sorted(missing)}")
    if not isinstance(frame["ts"].dtype,pd.DatetimeTZDtype):
        raise ValueError(f"{path.name} timestamps must be timezone-aware in the source file")
    if frame.empty:
        raise ValueError(f"{path.name} contains no executions")
    df=frame.copy()
    df["ts"]=pd.to_datetime(df["ts"],utc=True,errors="coerce")
    if df["ts"].isna().any():
        raise ValueError(f"{path.name} has null/invalid timestamps")
    for field in ("price",)+SIZE_FIELDS:
        df[field]=pd.to_numeric(df[field],errors="coerce")
    if df[["price",*SIZE_FIELDS]].isna().any().any():
        raise ValueError(f"{path.name} has null/invalid numeric fields")
    if not df["ts"].is_monotonic_increasing:
        raise ValueError(f"{path.name} timestamps are not monotonic")
    if not all(math.isfinite(float(x)) for field in ("price",)+SIZE_FIELDS for x in df[field]):
        raise ValueError(f"{path.name} contains non-finite numeric values")
    if (df[list(SIZE_FIELDS)]<0).any().any():
        raise ValueError(f"{path.name} contains negative sizes/counts")
    if (df["price"]<=0).any():
        raise ValueError(f"{path.name} contains non-positive trade prices")
    for field in SIZE_FIELDS:
        if not (df[field] == df[field].round()).all():
            raise ValueError(f"{path.name} field {field} contains fractional contract/count values")
    if not (df["bid_sz"]+df["ask_sz"]==df["volume"]).all():
        raise ValueError(f"{path.name} bid_sz + ask_sz does not reconcile to volume")
    if not all(abs(float(x)/TICK_SIZE-round(float(x)/TICK_SIZE))<=1e-7 for x in df["price"]):
        raise ValueError(f"{path.name} contains off-tick prices")
    symbols=sorted(df["symbol"].astype(str).unique().tolist())
    expected_symbol=instrument+contract
    if symbols!=[expected_symbol]:
        raise ValueError(f"{path.name} symbol mismatch: expected {expected_symbol}, got {symbols}")

    local=df["ts"].dt.tz_convert(NY)
    minute_of_day=local.dt.hour*60+local.dt.minute
    rth_mask=(minute_of_day>=9*60+30)&(minute_of_day<16*60)
    rth=df.loc[rth_mask].copy()
    rth_local=local.loc[rth_mask]
    rth_dates=sorted(rth_local.dt.date.astype(str).unique().tolist())
    target_date_mask=rth_local.dt.date.astype(str)==filename_date
    target_rth=rth.loc[target_date_mask]
    target_rth_local=rth_local.loc[target_date_mask]
    target_minutes=int(target_rth["ts"].dt.floor("min").nunique())
    unique_minutes=int(rth["ts"].dt.floor("min").nunique())
    rth_volume=int(target_rth["volume"].sum())
    rth_bid=int(target_rth["bid_sz"].sum())
    rth_ask=int(target_rth["ask_sz"].sum())
    rth_delta=rth_ask-rth_bid
    date_match=(rth_dates==[filename_date])
    return {
        "file":path.name,"instrument":instrument,"contract":contract,
        "filename_date":filename_date,"rows":int(len(df)),
        "contracts":int(df["volume"].sum()),"bid_executed_volume":int(df["bid_sz"].sum()),
        "ask_executed_volume":int(df["ask_sz"].sum()),"trade_count":int(df["trade_count"].sum()),
        "first_utc":df["ts"].iloc[0].isoformat(),"last_utc":df["ts"].iloc[-1].isoformat(),
        "symbols":symbols,"rth_rows":int(len(target_rth)),"rth_contracts":rth_volume,
        "rth_bid_executed_volume":rth_bid,
        "rth_ask_executed_volume":rth_ask,
        "rth_delta":rth_delta,
        "rth_first_et":target_rth_local.iloc[0].isoformat() if len(target_rth_local) else None,
        "rth_last_et":target_rth_local.iloc[-1].isoformat() if len(target_rth_local) else None,
        "rth_dates":rth_dates,"rth_date_matches_filename":date_match,
        "rth_rows_on_filename_date":int(len(target_rth)),
        "rth_minutes_with_prints_all_dates":unique_minutes,
        "rth_minutes_with_prints_filename_date":target_minutes,
        "rth_minutes_without_prints_filename_date":max(0,EXPECTED_RTH_MINUTES-target_minutes),
        "rth_minute_print_coverage_pct_filename_date":round(100*target_minutes/EXPECTED_RTH_MINUTES,2),
        "sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
        "validation":"pass" if date_match and len(target_rth)>0 else "needs_review",
    }


def build_inventory(directory: Path) -> dict:
    if not directory.is_dir():
        raise FileNotFoundError(directory)
    rows=[];ignored=[]
    for path in sorted(directory.glob("*_ticks.parquet")):
        if not FILE_PATTERN.fullmatch(path.name):
            ignored.append(path.name);continue
        rows.append(validate_tick_file(path))
    pairs=[]
    by_date={}
    for row in rows:
        by_date.setdefault(row["filename_date"],{}).setdefault(row["instrument"],[]).append(row)
    for date,items in sorted(by_date.items()):
        nq=items.get("NQ",[]);es=items.get("ES",[])
        if nq and es:
            for n in nq:
                for e in es:
                    pairs.append({"date":date,"nq_file":n["file"],"es_file":e["file"],
                        "same_contract_code":n["contract"]==e["contract"],
                        "both_valid":n["validation"]=="pass" and e["validation"]=="pass"})
    dates=sorted({r["filename_date"] for r in rows if r["validation"]=="pass"})
    weeks=sorted({pd.Timestamp(d).isocalendar().year*100+pd.Timestamp(d).isocalendar().week for d in dates})
    valid_pairs=[p for p in pairs if p["same_contract_code"] and p["both_valid"]]
    # Require matched dates with observed full ordinary RTH coverage in both instruments.
    # Multiple contract pairs on one date or unpaired dates in other weeks do not qualify.
    by_file={r["file"]:r for r in rows}
    full_pairs=[p for p in valid_pairs if all(
        by_file[p[key]]["rth_minutes_with_prints_filename_date"]==EXPECTED_RTH_MINUTES
        for key in ("nq_file","es_file"))]
    full_dates=sorted({p["date"] for p in full_pairs})
    full_weeks=sorted({pd.Timestamp(d).isocalendar().year*100+pd.Timestamp(d).isocalendar().week for d in full_dates})
    if not rows: status="no_recognized_tick_files"
    elif len(dates)==1: status="one_session_only_descriptive"
    elif len(weeks)==1: status="multiple_sessions_within_one_iso_week"
    else: status="multiple_weeks_present_require_research_review"
    return {
        "status":status,"directory":str(directory.relative_to(ROOT) if directory.is_relative_to(ROOT) else directory),
        "files_scanned":len(rows),"ignored_tick_files":ignored,"files":rows,
        "valid_filename_dates":dates,"distinct_iso_weeks":[str(x) for x in weeks],
        "nq_es_pairs":len(pairs),"valid_same_contract_pairs":len(valid_pairs),
        "pairs":pairs,"multiple_sessions_present":len(dates)>1,
        "multiple_iso_weeks_present":len(weeks)>1,
        "full_observed_rth_pair_dates":full_dates,
        "full_observed_rth_pair_weeks":[str(w) for w in full_weeks],
        "multiweek_orderflow_research_ready":len(full_weeks)>1,
        "readiness_note":"Full observed ordinary RTH paired dates across distinct ISO weeks are a minimum intake condition; not proof of feed completeness, early-close calendar coverage, statistical power or profitability.",
        "required_trade_fields":["timezone-aware ts","price","volume","bid_sz","ask_sz","trade_count","symbol/contract"],
        "additional_quote_fields_for_BBO_MBP":["ts","bid_price","ask_price","bid_size","ask_size","symbol/contract","sequence_number"],
        "data_use_limits":["Do not merge continuous ratio-adjusted OHLCV into executed-delta research.",
            "Executed bid/ask volume is not resting depth or proof of passive absorption.",
            "Keep source license, timezone semantics, exchange/feed timestamp meaning and rollover metadata with each batch.",
            "Do not purchase data or subscriptions without explicit user authorization."],
    }


def write_outputs(report: dict) -> None:
    REPORTS.mkdir(parents=True,exist_ok=True)
    OUT_JSON.write_text(json.dumps(report,indent=2),encoding="utf-8")
    pd.DataFrame(report["files"]).to_csv(OUT_CSV,index=False)
    lines=["# Fabio multi-day dated-contract tick intake","",
        "Date: 2026-12-01","",
        "Offline data validation only. No order-flow strategy, signals, fills, P&L or edge claim.","",
        f"- Status: {report['status']}",
        f"- Files scanned: {report['files_scanned']}",
        f"- Valid filename dates: {len(report['valid_filename_dates'])}",
        f"- ISO weeks represented: {len(report['distinct_iso_weeks'])}",
        f"- NQ/ES same-contract valid pairs: {report['valid_same_contract_pairs']}",
        f"- Multiweek research intake gate: {report['multiweek_orderflow_research_ready']}","",
        "| File | Instrument | Contract | Date | Rows | RTH rows | RTH volume | RTH delta | Filename-date print coverage | Validation |",
        "|---|---|---|---|---:|---:|---:|---:|---:|---|"]
    for row in report["files"]:
        lines.append(f"| {row['file']} | {row['instrument']} | {row['contract']} | {row['filename_date']} | {row['rows']} | {row['rth_rows']} | {row['rth_contracts']} | {row['rth_delta']} | {row['rth_minute_print_coverage_pct_filename_date']}% | {row['validation']} |")
    lines.extend(["","## Interpretation and limitations","",
        "- Filename-date coverage counts only 09:30-16:00 ET minutes on the date encoded in the filename; additional RTH dates remain visible and force needs_review.",
        "- A minute without a print is not automatically a feed gap.",
        "- Same-contract NQ/ES pairing is checked by filename date and contract code; matching dates alone are not enough.",
        "- The current sample is not considered multiweek merely because OHLCV bars exist for more dates. This intake gate only scans dated-contract tick files.",
        "- Multiweek presence is an intake condition, not a statistical sufficiency threshold.",
        "- BBO/MBP or MBO data must be stored separately with sequence/timestamp provenance; executed bid/ask volume cannot substitute for resting depth.",
        "- No data is uploaded, purchased, altered or redistributed by this script.","",
        "## Next gate","",
        "Place licensed dated-contract NQZ6/ESZ6 or other matching expiry tick files in a separate intake folder using the filename pattern INSTRUMENTCONTRACT_YYYY-MM-DD_ticks.parquet, then rerun this validator. Preserve the original source files and record timestamp semantics, vendor, timezone and license before analysis."])
    OUT_MD.write_text("\n".join(lines)+"\n",encoding="utf-8")


def main():
    report=build_inventory(DEFAULT_DIR)
    write_outputs(report)
    print(json.dumps({k:report[k] for k in ("status","files_scanned","valid_filename_dates",
        "distinct_iso_weeks","valid_same_contract_pairs","multiweek_orderflow_research_ready",
        "outputs") if k in report},indent=2))
    print("outputs",[str(x.relative_to(ROOT)) for x in (OUT_JSON,OUT_CSV,OUT_MD)])


if __name__=="__main__":main()
