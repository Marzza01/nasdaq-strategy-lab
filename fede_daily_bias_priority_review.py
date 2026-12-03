"""Pair prewindow and IFVG evidence without imputing a directional Daily Bias."""
from pathlib import Path
import json
import pandas as pd
from fede_daily_bias_review import validate_daily_bias_review, ANNOTATION_FIELDS

ROOT=Path(__file__).resolve().parent
REPORTS=ROOT/"reports"
OUT=REPORTS/"fede_daily_bias_priority_review_2026-12-03.json"


def build_review(pre,events):
    if pre.duplicated(["trading_date","window"]).any() or events.event_id.duplicated().any():
        raise ValueError("ambiguous identity")
    rows=[]
    for e in events.to_dict("records"):
        p=pre.loc[(pre.trading_date==e["trading_date"])&(pre.window==e["candidate_window"])]
        if len(p)!=1:
            raise ValueError("missing prewindow context")
        p=p.iloc[0]
        start=pd.Timestamp(p.context_available_at)
        cut=pd.Timestamp(e["ifvg_available_at_et"])
        if start.tzinfo is None or cut.tzinfo is None or start>=cut:
            raise ValueError("invalid chronology")
        periods={}
        for tf in (15,60,240):
            a="last_"+str(tf)+"m_"
            b="tf_"+str(tf)+"m_entry_"
            left=pd.Timestamp(p[a+"bucket_end"])
            right=pd.Timestamp(e[b+"bucket_end"])
            if left.tzinfo is None or right.tzinfo is None or not left<=start<cut or not left<=right<=cut:
                raise ValueError("future or reversed context")
            periods[str(tf)]={"prewindow_end":left.isoformat(),"decision_end":right.isoformat(),
                "prewindow_ohlc":[float(p[a+k]) for k in ("open","high","low","close")],
                "decision_ohlc":[float(e[b+k]) for k in ("open","high","low","close")],
                "new_completed_bar":bool(right>left)}
        for period in ("day","week"):
            for field in ("open","high","low","close"):
                k=f"prev_{period}_{field}"
                if float(p[k])!=float(e[k]):
                    raise ValueError("prior context mismatch")
        annotations={k:"" for k in ANNOTATION_FIELDS}
        gate=validate_daily_bias_review(dict(annotations,prewindow_context_status=p.prewindow_context_status))
        rows.append({"event_id":e["event_id"],"sweep_group_id":e["sweep_group_id"],
              "prewindow_at":start.isoformat(),"decision_at":cut.isoformat(),
              "prewindow_context_status":p.prewindow_context_status,
              "prior_day":[float(p["prev_day_"+k]) for k in ("open","high","low","close")],
              "prior_week":[float(p["prev_week_"+k]) for k in ("open","high","low","close")],
              "pdcc_position":float(p.prev_day_close_position),
              "timeframes":periods,"manual_annotations":annotations,"gate":gate,
              "source_review":["Day 22 01:00-16:00, 19:00-25:00, 28:00-32:00",
                  "Day 37 04:00-16:00","Day 47 00:00-14:00",
                  "2026 strategy: HTF context; source visual review pending"]})
    return rows


if __name__=="__main__":
    p=pd.read_csv(REPORTS/"fede_daily_bias_review_264.csv",keep_default_na=False)
    e=pd.read_csv(REPORTS/"fede_b2026_priority_event_time_context_2026-11-30.csv")
    rows=build_review(p,e)
    if len(rows)!=6 or len({r["sweep_group_id"] for r in rows})!=6:
        raise ValueError("unexpected cohort")
    OUT.write_text(json.dumps(rows,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print("Primary cases",len(rows),"unique",len({r["sweep_group_id"] for r in rows}))
    for tf in ("15","60","240"):
        print(tf,"new completed bar",sum(r["timeframes"][tf]["new_completed_bar"] for r in rows))
    print("eligible",sum(r["gate"]["eligible_for_candidate_review"] for r in rows))
