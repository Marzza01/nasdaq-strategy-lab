"""Descriptive comparison of existing Fede cases and Fabio horizontal execution flow."""
from pathlib import Path
import json
import pandas as pd
from fabio_executed_footprint import SAMPLE

ROOT=Path(__file__).resolve().parent
R=ROOT/"reports"
OUT=R/"methodology_case_contrast_review_2026-12-03.json"


def fede_cases(d,chron):
    c={r["event_id"]:r for r in chron}
    if len(c)!=len(chron) or {r["event_id"] for r in d}!=set(c) or len(d)!=len(c):
        raise ValueError("case cohort mismatch")
    rows=[]
    for r in d:
        a=c[r["event_id"]]
        if pd.Timestamp(r["decision_et"])!=pd.Timestamp(a["ifvg_available_at_et"]):
            raise ValueError("decision mismatch")
        same=a["penetration_window"]==a["candidate_window"]
        poi=sum(int(x["aligned_preexisting_intact_exit_no_opposite_close_through_decision"]) for x in r["poi_descriptors"])
        reached=int(r["original_target_prior_reached"])
        rows.append(dict(event_id=r["event_id"],decision_et=r["decision_et"],
            same_window=same,aligned_fvg_candidate_count=poi,proxy_target_prior_reached_minutes=reached,
            review_priority_only=bool(same and poi>0 and reached==0),
            manual_bias=None,manual_model=None,manual_target=None,source_validated=False,
            eligible_for_backtest=False))
    return rows


def horizontal(raw,start,end):
    a,b=map(pd.Timestamp,(start,end))
    if a.tzinfo is None or b.tzinfo is None or a>=b:raise ValueError("invalid interval")
    x=raw.loc[(raw.ts>=a)&(raw.ts<b)].copy()
    if x.empty or x.symbol.nunique()!=1 or not x.ts.is_monotonic_increasing or not x.ts.is_unique:
        raise ValueError("single ordered execution stream required")
    for k in ("volume","bid_sz","ask_sz"):
        v=x[k]
        if not (v>=0).all() or not v.eq(v.round()).all():raise ValueError("invalid sizes")
        x[k]=v.astype("int64")
    if not (x.volume>0).all() or not (x.bid_sz+x.ask_sz==x.volume).all():raise ValueError("volume mismatch")
    q=x.groupby("price",sort=True).agg(volume=("volume","sum"),bid=("bid_sz","sum"),ask=("ask_sz","sum"))
    q["delta"]=q.ask-q.bid
    def point(price):
        row=q.loc[price]
        return dict(price=float(price),volume=int(row.volume),bid=int(row.bid),ask=int(row.ask),delta=int(row.delta))
    volume=int(x.volume.sum());delta=int(x.ask_sz.sum())-int(x.bid_sz.sum())
    if int(q.volume.sum())!=volume or int(q.delta.sum())!=delta:raise ValueError("conservation failure")
    return dict(start=a.isoformat(),end=b.isoformat(),open=float(x.price.iloc[0]),close=float(x.price.iloc[-1]),
        volume=volume,delta=delta,volume_peak=point(q.volume.idxmax()),
        max_delta_level=point(q.delta.idxmax()),min_delta_level=point(q.delta.idxmin()),
        book_absorption=None,source_validated=False,eligible_for_trade_signal=False)


def main():
    d=json.loads((R/"fede_integrated_case_review_2026-12-03.json").read_text())["rows"]
    c=pd.read_csv(R/"fede_b2026_priority_chronology_audit_2026-11-30.csv").to_dict("records")
    f=fede_cases(d,c)
    raw=pd.read_parquet(SAMPLE/"NQZ6_2026-11-09_ticks.parquet")
    a=[horizontal(raw,"2026-11-09T"+s+":00-05:00","2026-11-09T"+e+":00-05:00") for s,e in (("10:00","10:05"),("10:05","10:10"),("10:10","10:15"))]
    OUT.write_text(json.dumps(dict(fede=f,fabio=a),indent=2)+chr(10),encoding="utf-8")
    print("Fede priority only",[r["event_id"] for r in f if r["review_priority_only"]])
    for r in a:print(r)

if __name__=="__main__":main()
