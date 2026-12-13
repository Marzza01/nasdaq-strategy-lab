"""Date-frozen five-session extension using archived 10-second OHLCV, not tick fills."""
from datetime import date
from fractions import Fraction
from collections import Counter
import pandas as pd
from fede_october_native_data414 import MONTHS,coverage,file_hash
from fede_2026_subminute_coverage import aggregate_complete
from fede_2026_source_schedule import NY
from fede_shared_session_economic438 import run,math_summary
from fede_shared_session_tick_outcome439 import one_session
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new
from fede_shared_session437 import FLAGS
from fede_day17_19_execution_review import ticks

DAYS=("2026-11-10","2026-11-11","2026-11-12","2026-11-13","2026-11-16")
SOURCE=MONTHS/"cme.mnq.bars.10s.2026-11.parquet"
SHA="27982d03da7384a5ba210edffe3640c29c836ea2cdd331d1bae88ce614d8a2a2"
POLICY=dict(selection="first five weekdays after Nov9, fixed before outcome calculation",
    entry="first 10s bar start strictly after cutoff, open plus adverse tick",
    stop="if opening beyond stop use adverse open, otherwise stop; adverse exit tick",
    target="target threshold minus adverse tick, no favorable gap credit",
    same_bar="stop first; no target credit in entry bar",
    session_end="last 10s close before 11 NY plus adverse tick",
    risk="same USD50 planned cap, recheck entry, no resize",fees="3/2",contracts=1,
    clock="exit time denotes completed bar availability, not exact fill time",
    session_budget="reuse one accepted entry per session; simultaneous cuts abstain",
    source_selection_certified=False)

def bars_for(x,day):
    a=pd.Timestamp(day+" 07:00",tz=NY).tz_convert("UTC");end=a+pd.Timedelta(hours=4)
    f=x[(x.ts>=a)&(x.ts<end)]
    if len(f)!=1440 or not coverage(f.set_index("ts"),a,end,10)["complete"] or (f.volume<=0).any():
        raise ValueError("Incomplete fixed session "+day)
    half,partial=aggregate_complete(f,30);minute,partial2=aggregate_complete(f,60)
    if partial or partial2 or len(half)!=480 or len(minute)!=240:raise ValueError("Aggregate coverage mismatch")
    def rows(t):
        return [dict(timestamp=k.to_pydatetime(),**{c:float(v[c]) for c in ("open","high","low","close")}) for k,v in t.iterrows()]
    h,m=rows(half),rows(minute)
    for i,b in enumerate(m):
        u,v=h[2*i:2*i+2]
        if (u["open"],max(u["high"],v["high"]),min(u["low"],v["low"]),v["close"])!=tuple(b[k] for k in ("open","high","low","close")):raise ValueError("OHLC mismatch")
        if int(half.iloc[2*i:2*i+2].volume.sum())!=int(minute.iloc[i].volume):raise ValueError("Volume mismatch")
    session=f[f.ts>=a+pd.Timedelta(minutes=150)]
    tape=[dict(t=r.ts,**{k:ticks(getattr(r,k)) for k in ("open","high","low","close")}) for r in session.itertuples()]
    return (h,m,[int(v) for v in half.volume]),tape

def simulate(b,tape):
    side=b["side"];stop=b["stop"];target=b["target"];cut=pd.Timestamp(b["cut"])
    if type(side) is not int or side not in (-1,1):raise ValueError("Explicit side required")
    meta={k:b[k] for k in ("model","id","cut","binding_sha256")}
    xs=[v for v in tape if v["t"]>cut]
    if not xs:return dict(meta,status="no_post_cut_print",entry_at=None,exit_at=None,net_usd=None)
    en=xs[0];entry=en["open"]+side;at=en["t"].isoformat()
    risk=Fraction(side*(entry-stop)+1,2)+Fraction(3,2)
    meta.update(entry_at=at,entry_risk_usd=str(risk))
    if not 0<side*(entry-stop) or not 0<side*(target-entry):
        return dict(meta,status="entry_bracket_invalid",exit_at=None,net_usd=None)
    if risk>50:return dict(meta,status="entry_risk_exceeds_budget",exit_at=None,net_usd=None)
    for i,v in enumerate(xs):
        adverse=v["low"] if side==1 else v["high"];favorable=v["high"] if side==1 else v["low"]
        if side*(adverse-stop)<=0:
            exit_px=(v["open"] if side*(v["open"]-stop)<0 else stop)-side;reason="stop";break
        if i>0 and side*(favorable-target)>=0:
            exit_px=target-side;reason="target";break
    else:
        v=xs[-1];exit_px=v["close"]-side;reason="session_end"
    return dict(meta,status="simulated_closed",exit_at=(v["t"]+pd.Timedelta(seconds=10)).isoformat(),exit_reason=reason,
        net_usd=str(Fraction(side*(exit_px-entry),2)-Fraction(3,2)),intrabar_fill_time_unresolved=True)

def totals(rows):
    p=[Fraction(r["net_usd"]) for r in rows if r["net_usd"] is not None]
    return dict(status_counts=dict(Counter(r["status"] for r in rows)),closed=len(p),net_usd=str(sum(p,Fraction(0))),
        wins=sum(v>0 for v in p),losses=sum(v<0 for v in p),zero=sum(v==0 for v in p))

def build():
    if file_hash(SOURCE)!=SHA:raise ValueError("Frozen bar archive changed")
    x=pd.read_parquet(SOURCE);sessions=[]
    for day in DAYS:
        m,tape=bars_for(x,day);brackets=[]
        s=run(day=date.fromisoformat(day),feed_id="HFD_MNQ_10s_Nov2026",market_input=m,bar_source_sha256=SHA,bracket_sink=brackets.append)
        byid={(b["model"],b["id"],b["cut"]):b for b in brackets}
        if len(byid)!=len(brackets):raise ValueError("Ambiguous bracket")
        selected=[]
        for c in s["cases"]:
            e=c["economic"]
            if e is None:continue
            b=byid[(c["model"],c["id"],c["cut"])]
            if b["binding_sha256"]!=c["binding_sha256"] or math_summary(b["entry"],b["stop"],b["target"],b["side"])!=e:raise ValueError("Bracket identity mismatch")
            if e["within_risk_cap"] and e["positive_net_reward"]:selected.append(b)
        independent=[simulate(b,tape) for b in selected];budget=one_session(independent)
        q=dict(day=day,screen_sha256=s["screen_sha256"],stats=s["stats"],eligible=len(selected),independent=independent,
            one_session=budget,independent_totals=totals(independent),one_session_totals=totals(budget))
        sessions.append(q);print(day,s["stats"],q["one_session_totals"],flush=True)
    r=dict(format="fede_shared_session_10s_extension/v1",dates=list(DAYS),source_sha256=SHA,policy=POLICY,
        policy_sha256=digest(POLICY),sessions=sessions,
        independent_totals=totals([v for s in sessions for v in s["independent"]]),
        one_session_totals=totals([v for s in sessions for v in s["one_session"]]),
        prior_archive_exposed=True,independent_holdout=False,not_tick_execution_equivalent=True,
        source_model_certified=False,source_eligibility_unresolved=True,raw_prices_published=False,**FLAGS)
    return dict(r,extension_sha256=digest(r))

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",required=True);a=p.parse_args()
    r=build();write_new(a.output,canonical(r).encode("utf-8"));print("TOTAL",r["independent_totals"],r["one_session_totals"],r["extension_sha256"],flush=True)
