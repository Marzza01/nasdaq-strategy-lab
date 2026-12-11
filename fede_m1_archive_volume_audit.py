"""Bounded M1 archive volume discrepancy audit, with one available tick day."""
from datetime import date
from hashlib import sha256
import json
import numpy as np
import pandas as pd
from fede_2026_asia_pm_candidates import ROOT,DATA
from fede_validation_coverage import utc_window
from fede_2026_subminute_coverage import aggregate_complete
from fede_m1_archive_trigger_agreement import PUBLIC as PARENT,FIELDS
from hfd_mnq_tick_intake import validate_frame
from tick_bar_reconciliation import aggregate_ticks

PUBLIC=ROOT/"reports/fede_m1_archive_volume_section300_2026-12-11.json"
TICK=ROOT/"data/sample/hfd/cme.mnq.tick.MNQZ6.2026-11-09.parquet"
TICK_REPORT=ROOT/"reports/hfd_mnq_tick_sample_validation_2026-12-05.json"

def h(p):return sha256(p.read_bytes()).hexdigest()

def paired(a,b,want):
    # Normalize units but not clock values; never silently shift timestamps.
    for f in (a,b):
        if f.index.tz is None or f.index.has_duplicates or not f.index.is_monotonic_increasing:
            raise ValueError("Invalid paired timestamps")
        if not np.array_equal(f.index.as_unit("ns").asi8,want.as_unit("ns").asi8):
            raise ValueError("Incomplete or shifted paired timestamps")
        v=f.volume.to_numpy(dtype=float)
        if not np.isfinite(v).all() or (v<0).any() or (v!=np.floor(v)).any():
            raise ValueError("Invalid volume")
    if not np.array_equal(a[list(FIELDS)].to_numpy(),b[list(FIELDS)].to_numpy()):
        raise ValueError("Prior OHLC agreement changed")
    return a.volume.to_numpy(dtype=np.int64)-b.volume.to_numpy(dtype=np.int64)

def summarize(delta):
    ix=np.flatnonzero(delta)
    # A zero adjacent sum is only a diagnostic, not evidence of a clock shift.
    return dict(mismatches=len(ix),positive=int((delta>0).sum()),negative=int((delta<0).sum()),
        signed_difference=int(delta.sum()),absolute_difference=int(abs(delta).sum()),
        max_absolute_difference=int(abs(delta).max()) if len(delta) else 0,
        differing_minutes_with_opposite_adjacent_equal_delta=sum(
            any(0<=j<len(delta) and delta[j]==-delta[i] for j in (i-1,i+1)) for i in ix))

def build():
    parent=json.loads(PARENT.read_text(encoding="utf-8"))
    files=[ROOT/"data/mnq"/x["file"] for x in parent["sources"]]
    if any(h(p)!=x["sha256"] for p,x in zip(files,parent["sources"])) or h(DATA)!=parent["baseline_sha256"]:
        raise ValueError("Archive identity changed")
    tick_report=json.loads(TICK_REPORT.read_text(encoding="utf-8"))
    if h(TICK)!=tick_report["validation"]["sha256"]:raise ValueError("Tick identity changed")
    raw=pd.concat([pd.read_parquet(p) for p in files],ignore_index=True)
    agg,_=aggregate_complete(raw,60)
    one=pd.read_csv(DATA);one["ts"]=pd.to_datetime(one.timestamp,utc=True);one=one.set_index("ts").sort_index()
    if one.index.has_duplicates:raise ValueError("Duplicate baseline")
    rows=[];deltas=[];sample=None
    for r in parent["rows"]:
        p,s,e=utc_window(date.fromisoformat(r["day"]),"ny_am_0930_1100")
        want=pd.date_range(p,e,freq="min",inclusive="left")
        a,b=agg.loc[want],one.loc[want]
        delta=paired(a,b,want)
        stats=summarize(delta)
        if stats["mismatches"]!=r["volume_mismatch_minutes"]:raise ValueError("Parent mismatch count changed")
        row=dict(day=r["day"],**stats,preopen_mismatches=int(np.count_nonzero(delta[:120])),
            operating_mismatches=int(np.count_nonzero(delta[120:])))
        if r["day"]=="2026-11-09":
            ticks=pd.read_parquet(TICK)
            validation=validate_frame(ticks,expected_symbol="MNQZ6")
            if validation["rows"]!=tick_report["validation"]["rows"]:raise ValueError("Tick row count changed")
            t=aggregate_ticks(ticks).set_index("ts").loc[want]
            da,db=paired(t,a,want),paired(t,b,want)
            sample=dict(day=r["day"],compared_minutes=len(want),tick_rows_in_window=int(((ticks.ts>=p)&(ticks.ts<e)).sum()),
                ticks_vs_10s=summarize(da),ticks_vs_1m=summarize(db),
                discrepant_minutes_matching_10s=int(((delta!=0)&(da==0)).sum()),
                discrepant_minutes_matching_1m=int(((delta!=0)&(db==0)).sum()),
                same_vendor_tick_bar_not_independent=True)
        rows.append(row);deltas.append(delta)
    if sample is None:raise ValueError("Expected available tick session")
    totals={k:sum(r[k] for r in rows) for k in ("mismatches","positive","negative","signed_difference",
        "absolute_difference","preopen_mismatches","operating_mismatches","differing_minutes_with_opposite_adjacent_equal_delta")}
    totals["max_absolute_difference"]=max(r["max_absolute_difference"] for r in rows)
    return dict(parent_sha256=h(PARENT),tick_sha256=h(TICK),tick_report_sha256=h(TICK_REPORT),
        totals=totals,rows=rows,tick_sample=sample,windows=len(rows),
        discrepant_windows_without_tick_evidence=sum(r["mismatches"]>0 and r["day"]!=sample["day"] for r in rows),
        difference_sign="10s_aggregated_minus_baseline_1m",cause_confirmed=False,
        exchange_completeness_authenticated=False,source_adjudicated=False,raw_prices_published=False,execution_authorized=False)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({k:r[k] for k in ("totals","tick_sample","discrepant_windows_without_tick_evidence")},indent=2))
