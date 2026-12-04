"""Quarantined price/volume descriptors; exact-row collapse is sensitivity, not correction."""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
import pandas as pd
from fabio_syncster_sample_audit import FILES, OUT as AUDIT
from fabio_orderflow_features import value_area
from fabio_profile_framing import compare_daily_profiles

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fabio_syncster_profile_sensitivity_2026-12-03.json"

def profile(x):
    if x.empty or not np.isfinite(x[["price","volume"]].to_numpy()).all():
        raise ValueError("nonempty finite records required")
    if not (x.volume>0).all() or not x.volume.eq(x.volume.round()).all() or not (x.price>0).all() or not x.price.mul(4).eq(x.price.mul(4).round()).all():
        raise ValueError("positive integer volume and exact quarter point prices required")
    hist=x.assign(volume=x.volume.astype("int64")).groupby("price",sort=True).volume.sum().to_dict()
    poc,val,vah=value_area(hist)
    return dict(records=len(x),volume=int(sum(hist.values())),poc=poc,val=val,vah=vah,
        value_area_volume=int(sum(v for k,v in hist.items() if val<=k<=vah)),
        price_levels=len(hist),delta=None)

def session(x,date,cutoff):
    a=pd.Timestamp(date+" 09:30",tz="America/New_York")
    b=a+pd.Timedelta(minutes=390)
    cut=pd.Timestamp(cutoff)
    if cut.tzinfo is None or cut<b:raise ValueError("full prior session required")
    y=x.loc[(x.ts>=a)&(x.ts<b)]
    if y.empty or y.symbol.nunique()!=1:raise ValueError("single source symbol required")
    mins=pd.DatetimeIndex(y.ts.dt.tz_convert("America/New_York").dt.floor("min").unique()).sort_values()
    if not mins.equals(pd.date_range(a,b,freq="min",inclusive="left")):raise ValueError("incomplete observed minute coverage")
    all_rows=profile(y)
    collapsed=profile(y.drop_duplicates())
    return dict(symbol=str(y.symbol.iloc[0]),session_date=date,available_at=b.isoformat(),
        published_rows=all_rows,exact_row_collapse_sensitivity=collapsed,
        removed_record_count=all_rows["records"]-collapsed["records"],
        removed_volume=all_rows["volume"]-collapsed["volume"],
        change={k:collapsed[k]-all_rows[k] for k in ("poc","val","vah")},
        source_validated=False,eligible_for_trade_signal=False)

def build(root):
    audit=json.loads(AUDIT.read_text())
    files={f["file"]:f for f in audit["files"]}
    rows=[]
    for name in FILES:
        p=Path(root)/name
        if hashlib.sha256(p.read_bytes()).hexdigest()!=files[name]["sha256"]:raise ValueError("source hash mismatch")
        x=pd.read_parquet(p)
        for s in files[name]["sessions"]:
            if s["complete_observed_minutes"]:
                date=s["date"]
                rows.append(session(x,date,date+"T16:00:00-04:00"))
    ids=[(r["symbol"],r["session_date"]) for r in rows]
    if len(set(ids))!=len(ids):raise ValueError("overlapping source sessions")
    rows.sort(key=lambda r:(r["symbol"],r["session_date"]))
    comparisons=[]
    for sym in ("NQ","ES"):
        rr=[r for r in rows if r["symbol"]==sym]
        for a,b in zip(rr,rr[1:]):
            modes={}
            for mode in ("published_rows","exact_row_collapse_sensitivity"):
                modes[mode]=compare_daily_profiles(dict(session_date=a["session_date"],**a[mode]),dict(session_date=b["session_date"],**b[mode]))
            sign=lambda m:1 if m["both_value_area_bounds_higher"] else -1 if m["both_value_area_bounds_lower"] else 0
            comparisons.append(dict(symbol=sym,earlier=a["session_date"],later=b["session_date"],
                calendar_days_between=(pd.Timestamp(b["session_date"])-pd.Timestamp(a["session_date"])).days,
                comparison_available=b["available_at"],**modes,
                area_direction_changes=sign(modes["published_rows"])!=sign(modes["exact_row_collapse_sensitivity"]),
                overlap_status_changes=modes["published_rows"]["value_areas_overlap"]!=modes["exact_row_collapse_sensitivity"]["value_areas_overlap"],manual_bias=None))
    return dict(rows=rows,comparisons=comparisons,summary=dict(profiles=len(rows),level_changes=sum(any(r["change"].values()) for r in rows),
        poc_changes=sum(r["change"]["poc"]!=0 for r in rows),comparison_count=len(comparisons),
        area_direction_changes=sum(r["area_direction_changes"] for r in comparisons),overlap_status_changes=sum(r["overlap_status_changes"] for r in comparisons)),
        source="Syncster quarantined files",value_area_convention="existing 68 percent engineering convention",quarantined=True,approved_for_backtest=False,approved_for_delta=False,manual_merge=None)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root");a=p.parse_args()
    r=build(a.root);OUT.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(r["summary"])
    for x in r["rows"]:print(x["symbol"],x["session_date"],x["published_rows"]["volume"],x["published_rows"]["poc"],x["published_rows"]["val"],x["published_rows"]["vah"],x["removed_volume"],x["change"])
    for x in r["comparisons"]:
        if x["area_direction_changes"] or x["overlap_status_changes"]:print("changed comparison",x)
