"""Replay all geometric inversions before the selected October 7 case.
Neither a geometric event nor a pivot is an author-adjudicated opportunity.
"""
from pathlib import Path
from collections import Counter
import json
import pandas as pd
from fede_full_session_data import load_symbol,session_open_for
from fede_2026_ifvg import detect_ifvg_events

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fede_oct07_opening_opportunity_review_2026-12-03.json"

def replay(minute,start,cut,session_start):
    start,cut,session_start=map(pd.Timestamp,(start,cut,session_start))
    if any(t.tzinfo is None for t in (start,cut,session_start)) or not session_start<=start<cut:
        raise ValueError("invalid chronology")
    if not isinstance(minute.index,pd.DatetimeIndex) or minute.index.tz is None or not minute.index.is_monotonic_increasing or not minute.index.is_unique:
        raise ValueError("ordered unique aware minutes required")
    x=minute.loc[(minute.index>=session_start)&(minute.index<cut),["open","high","low","close"]]
    if not x.index.equals(pd.date_range(session_start,cut,freq="min",inclusive="left")):
        raise ValueError("missing minute")
    inversions=[]
    for tf in (1,2,3,5,15):
        duration=pd.Timedelta(minutes=tf)
        bars=x.resample(f"{tf}min",origin=session_start).agg({"open":"first","high":"max","low":"min","close":"last"})
        bars=bars.loc[bars.index+duration<=cut]
        inputs=[dict(timestamp=t.to_pydatetime(),**r) for t,r in zip(bars.index,bars.to_dict("records"))]
        for ev in detect_ifvg_events(inputs,tf):
            available=bars.index[ev.inverted_index]+duration
            if not start<available<=cut:continue
            formed=bars.index[ev.created_index]+duration
            inversions.append(dict(tf=tf,formed_et=formed.isoformat(),available_et=available.isoformat(),direction=ev.signal_direction,
                lower=ev.lower,upper=ev.upper,close=float(bars.close.iloc[ev.inverted_index]),
                formed_before_window=bool(formed<=start),before_selected_decision=bool(available<cut),manual_model=None,eligible_for_backtest=False))
    # Track every confirmed strict unique local 1m pivot formed within the window.
    # Retain only first later strict penetration with a same-minute close back across.
    w=x.loc[x.index>=start]
    sweeps=[]
    for width in (1,2):
        for i in range(width,len(w)-width):
            for col,direction in (("high",1),("low",-1)):
                s=w[col].iloc[i-width:i+width+1]
                val=float(s.iloc[width])
                if not ((s.drop(s.index[width])*direction)<val*direction).all():continue
                confirmed=w.index[i+width]+pd.Timedelta(minutes=1)
                post=w.loc[w.index>=confirmed]
                cross=post.loc[post[col]*direction>val*direction]
                if cross.empty:continue
                t=cross.index[0];row=cross.iloc[0]
                if row.close*direction>=val*direction:continue
                available=t+pd.Timedelta(minutes=1)
                sweeps.append(dict(width=width,side=col,price=val,pivot_et=w.index[i].isoformat(),confirmed_et=confirmed.isoformat(),
                    penetration_available_et=available.isoformat(),penetration_extreme=float(row[col]),close=float(row.close),
                    earlier_than_selected=bool(available<cut),source_liquidity_selected=None))
    inversions.sort(key=lambda r:(r["available_et"],r["tf"],r["formed_et"]))
    sweeps.sort(key=lambda r:(r["penetration_available_et"],r["width"],r["price"]))
    earlier=[r for r in inversions if r["before_selected_decision"]]
    s=dict(earlier_inversions=len(earlier),earlier_by_tf=dict(Counter(str(r["tf"]) for r in earlier)),
        earlier_formed_in_window=sum(not r["formed_before_window"] for r in earlier),
        earlier_distinct_close_times=len({r["available_et"] for r in earlier}),
        earlier_local_pivot_reclaims=sum(r["earlier_than_selected"] for r in sweeps))
    return dict(start=start.isoformat(),cut=cut.isoformat(),summary=s,inversions=inversions,local_pivot_reclaims=sweeps,
        earlier_manipulation_absence_verified=False,source_validated=False,eligible_for_backtest=False)

def main():
    x=load_symbol("MNQ")[0].set_index("timestamp_local").sort_index()
    start=pd.Timestamp("2026-10-07 09:30",tz="America/New_York")
    cut=pd.Timestamp("2026-10-07 10:28",tz="America/New_York")
    r=replay(x,start,cut,session_open_for(start.date()))
    OUT.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(r["summary"])
    print("earlier in-window first inversions",[(a["tf"],a["formed_et"],a["available_et"],a["direction"],a["lower"],a["upper"]) for a in r["inversions"] if not a["formed_before_window"] and a["before_selected_decision"]][:25])
    print("reclaims",r["local_pivot_reclaims"][:15])
if __name__=="__main__":main()
