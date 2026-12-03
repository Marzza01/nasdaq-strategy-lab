"""Descriptive hourly comparison inspired by the 2025 lesson, not a bias rule."""
from pathlib import Path
import json
import pandas as pd

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/"reports/fede_daily_bias_chart_pair/evidence.json"
OUT=ROOT/"reports/fede_f01_prewindow_hour_comparison_2026-12-03.csv"


def comparison(items):
    out=[]
    for item in items:
        if item["stage"]!="prewindow":
            continue
        cut=pd.Timestamp(item["cutoff"])
        if cut.tzinfo is None:
            raise ValueError("aware cutoff required")
        day=cut.tz_convert("America/New_York").date()
        def bar(hour):
            a=pd.Timestamp(f"{day} {hour:02d}:00",tz="America/New_York")
            b=a+pd.Timedelta(hours=1)
            z=[r for r in item["panels"]["60m"]
               if pd.Timestamp(r["start"])==a and pd.Timestamp(r["end"])==b and b<=cut]
            if len(z)>1:
                raise ValueError("ambiguous hourly bar")
            return z[0] if z else None
        a,b=bar(7),bar(8)
        row=dict(event_id=item["event_id"],prewindow_cutoff=item["cutoff"],
                 reference_available=bool(a),hour08_available=bool(b),
                 prior_hour_low=None,prior_hour_high=None,hour08_low=None,hour08_high=None,
                 hour08_close=None,lower_excursion=None,upper_excursion=None,
                 close_below_prior_low=None,close_above_prior_high=None,
                 manual_relevant_swing="",manual_daily_bias="",eligible_for_trade_signal=False)
        if a and b:
            row.update(prior_hour_low=a["low"],prior_hour_high=a["high"],
                       hour08_low=b["low"],hour08_high=b["high"],hour08_close=b["close"],
                       lower_excursion=b["low"]<a["low"],upper_excursion=b["high"]>a["high"],
                       close_below_prior_low=b["close"]<a["low"],
                       close_above_prior_high=b["close"]>a["high"])
        out.append(row)
    if len({r["event_id"] for r in out})!=len(out):
        raise ValueError("duplicate prewindow case")
    return pd.DataFrame(out)


if __name__=="__main__":
    rows=comparison(json.loads(SOURCE.read_text(encoding="utf-8")))
    if len(rows)!=6 or int(rows.hour08_available.sum())!=5:
        raise ValueError("unexpected primary cohort")
    rows.to_csv(OUT,index=False)
