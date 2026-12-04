"""Neutral one-sided swing breaks through each archived IFVG decision; not SMT validation."""
from pathlib import Path
import json
import pandas as pd
from fede_smt_pivot_audit import load_aligned_timeframe,_split_contiguous,_bars_for_segment,scan_aligned_segment

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fede_smt_event_context_review_2026-12-03.json"


def context(frame,event,tf,width):
    pen=pd.Timestamp(event["penetration_available_at_et"])
    cut=pd.Timestamp(event["ifvg_available_at_et"])
    if pen.tzinfo is None or cut.tzinfo is None or pen>cut:raise ValueError("invalid event chronology")
    day=str(event["trading_date"])
    duration=pd.Timedelta(minutes=tf)
    past=frame.loc[(frame.trading_date.astype(str)==day)&(frame.timestamp_utc+duration<=cut)].copy()
    segments=_split_contiguous(past,tf)
    observed=[]
    for s in segments:
        if len(s)<2*width+1:continue
        result=scan_aligned_segment(_bars_for_segment(s,tf,"nq"),_bars_for_segment(s,tf,"es"),tf,width,width,day)
        observed.extend(result["events"])
    same=[x for x in observed if pen<=pd.Timestamp(x["available_at_utc"])<=cut]
    prior=[x for x in observed if pd.Timestamp(x["available_at_utc"])<pen]
    # Do not claim no SMT if no events under this particular pivot/segment convention.
    return dict(event_id=event["event_id"],tf=tf,width=width,penetration=pen.isoformat(),decision=cut.isoformat(),
        common_closed_bars=len(past),segments=len(segments),before_penetration_count=len(prior),
        events_between_penetration_and_decision=same,latest_prior_event=prior[-1] if prior else None,
        manual_smt_direction=None,manual_protected_swing=None,manual_expiry=None,eligible_for_trade_signal=False)


def main():
    e=pd.read_csv(ROOT/"reports/fede_b2026_priority_chronology_audit_2026-11-30.csv").to_dict("records")
    rows=[]
    for tf in (1,5,15):
        f,_=load_aligned_timeframe(tf)
        for ev in e:
            for width in (2,3,5):rows.append(context(f,ev,tf,width))
    counts=dict(rows=len(rows),rows_with_interval_event=sum(bool(r["events_between_penetration_and_decision"]) for r in rows),
        interval_events=sum(len(r["events_between_penetration_and_decision"]) for r in rows),
        event_variants_with_interval_event=len({r["event_id"] for r in rows if r["events_between_penetration_and_decision"]}))
    OUT.write_text(json.dumps(dict(summary=counts,rows=rows),indent=2)+chr(10),encoding="utf-8")
    print("SMT",counts)
if __name__=="__main__":main()
