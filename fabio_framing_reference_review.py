"""Explicit prior-session framing: observed coverage, never automatic merge/bias."""
from pathlib import Path
import json
import pandas as pd
from fabio_profile_framing import build_daily_profiles, build_composite_profile, compare_daily_profiles
from fabio_executed_footprint import SAMPLE
from fabio_orderflow_features import NY

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fabio_framing_reference_review_2026-12-03.json"


def framing_reference(raw,target_date,selected_dates,merge_requested=False):
    target=pd.Timestamp(target_date).date().isoformat()
    dates=list(selected_dates)
    if not dates or dates!=sorted(set(dates)) or any(d>=target for d in dates):
        raise ValueError("unique ordered prior dates required")
    if not isinstance(merge_requested,bool):
        raise ValueError("explicit merge decision required")
    if not isinstance(raw.ts.dtype,pd.DatetimeTZDtype):
        raise ValueError("aware timestamp source required")
    cutoff=pd.Timestamp(f"{target} 09:30",tz=NY)
    ts=pd.to_datetime(raw.ts,utc=True)
    local=ts.dt.tz_convert(NY)
    x=raw.loc[(ts<cutoff)&local.dt.date.astype(str).isin(dates)].copy()
    if x.empty:
        raise ValueError("no selected prior prints")
    profiles,hists=build_daily_profiles(x)
    selected=profiles.loc[profiles.session_date.isin(dates)].reset_index(drop=True)
    if selected.session_date.tolist()!=dates:
        raise ValueError("selected prior session unavailable")
    if not selected.rth_minutes_with_prints.eq(390).all():
        raise ValueError("incomplete observed minute coverage; review manually")
    rows=selected.to_dict("records")
    comparisons=[compare_daily_profiles(a,b) for a,b in zip(rows,rows[1:])]
    if merge_requested and len(rows)<2:
        raise ValueError("at least two explicit prior profiles required for merge")
    composite=build_composite_profile(hists,dates) if merge_requested else None
    return dict(target_date=target,decision_cutoff_et=cutoff.isoformat(),selected_dates=dates,
                profiles=rows,comparisons=comparisons,composite=composite,
                status="one_prior_profile_only" if len(rows)==1 else "manual_framing_review",
                coverage_note="390 observed print minutes per selected ordinary cash session; not independent feed completeness",
                merge_requested=merge_requested,regime_manual=None,bias_manual=None,
                eligible_for_trade_signal=False)


def main():
    raw=pd.read_parquet(SAMPLE/"NQZ6_2026-11-09_ticks.parquet")
    r=framing_reference(raw,"2026-11-10",["2026-11-09"])
    OUT.write_text(json.dumps(r,indent=2)+"\n",encoding="utf-8")
    print("prior profiles",len(r["profiles"]),"comparisons",len(r["comparisons"]),"status",r["status"])

if __name__=="__main__":main()
