"""Rebuild exact HTF context for every archived IFVG variant; no directional labels."""
from pathlib import Path
import json
import pandas as pd
from fede_daily_bias_priority_review import build_review
from fede_daily_bias_chart_pair import select, weekly_observed, page, PANELS

ROOT=Path(__file__).resolve().parent
R=ROOT/"reports"
DATA=ROOT/"data/derived/fede_full_session"
OUT=R/"fede_exact_variant_context_2026-12-03.json"
CHART=R/"fede_exact_variant_context_2026-12-03.html"


def rebuild(pre,events,frames):
    result=[]
    for a in events.to_dict("records"):
        p=pre.loc[(pre.trading_date==a["trading_date"])&(pre.window==a["candidate_window"])]
        if len(p)!=1:raise ValueError("ambiguous prewindow context")
        p=p.iloc[0]
        cut=pd.Timestamp(a["ifvg_available_at_et"])
        if cut.tzinfo is None:raise ValueError("aware cutoff required")
        row=dict(a)
        for period in ("day","week"):
            for k in ("open","high","low","close"):
                row[f"prev_{period}_{k}"]=p[f"prev_{period}_{k}"]
        for tf,f in frames.items():
            latest=select(f,cut,tf,1)[0]
            prefix=f"tf_{tf}m_entry_"
            row[prefix+"bucket_end"]=latest["end"]
            for k in ("open","high","low","close"):
                row[prefix+k]=latest[k]
        result.append(row)
    return build_review(pre,pd.DataFrame(result))


def main():
    pre=pd.read_csv(R/"fede_daily_bias_review_264.csv",keep_default_na=False)
    events=pd.read_csv(R/"fede_b2026_priority_chronology_audit_2026-11-30.csv")
    frames={tf:pd.read_parquet(DATA/f"MNQ_{tf}m.parquet") for tf in (15,60,240)}
    rows=rebuild(pre,events,frames)
    primary=json.loads((R/"fede_daily_bias_priority_review_2026-12-03.json").read_text())
    mapped={x["event_id"]:x for x in rows}
    for r in primary:
        if mapped[r["event_id"]]!=r:raise ValueError("primary reconstruction mismatch")
    if len(rows)!=7 or len({r["sweep_group_id"] for r in rows})!=6:raise ValueError("cohort mismatch")
    alt=next(r for r in rows if r["event_id"] not in {x["event_id"] for x in primary})
    cut=alt["decision_at"];date=alt["event_id"].split("|")[0]
    panels={"weekly":weekly_observed(pd.read_parquet(DATA/"MNQ_daily_context.parquet"),cut,date)}
    for tf,n in PANELS:
        f=frames[tf] if tf in frames else pd.read_parquet(DATA/f"MNQ_{tf}m.parquet")
        panels["daily" if tf==1380 else str(tf)+"m"]=select(f,cut,tf,n)
    CHART.write_text(page(alt["event_id"],"decision",cut,panels),encoding="utf-8")
    OUT.write_text(json.dumps(rows,indent=2,allow_nan=False)+chr(10),encoding="utf-8")
    print("7 exact contexts; 6 primary contexts reproduced")
    for k,x in alt["timeframes"].items():print(k,x["decision_end"],x["decision_ohlc"])

if __name__=="__main__":main()
