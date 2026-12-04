"""Explicit composite contrast on quarantined root-symbol records; never a merge rule."""
from pathlib import Path
import argparse, hashlib, json
import pandas as pd
from fabio_syncster_sample_audit import FILES, OUT as AUDIT
from fabio_syncster_profile_sensitivity import profile

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fabio_syncster_composite_context_2026-12-03.json"
CASES=(
    (["2025-09-22","2025-09-23"],"2025-09-24"),
    (["2025-09-23","2025-09-24"],"2025-09-25"),
    (["2025-09-22","2025-09-23","2025-09-24"],"2025-09-25"),
    (["2025-09-25","2025-09-26"],"2025-09-29"),
    (["2025-09-29","2025-09-30"],"2025-10-01"),
    (["2025-10-01","2025-10-02","2025-10-03"],"2025-10-06"),
)

def interval(raw,date,minutes):
    a=pd.Timestamp(date+" 09:30",tz="America/New_York")
    b=a+pd.Timedelta(minutes=minutes)
    x=raw.loc[(raw.ts>=a)&(raw.ts<b)]
    obs=pd.DatetimeIndex(x.ts.dt.tz_convert("America/New_York").dt.floor("min").unique()).sort_values()
    if not obs.equals(pd.date_range(a,b,freq="min",inclusive="left")):
        raise ValueError("incomplete observed interval")
    return x,b

def partition(x,p):
    masks=(x.price<p["val"],x.price.between(p["val"],p["vah"]),x.price>p["vah"])
    v={k:int(x.loc[m,"volume"].sum()) for k,m in zip(("below","inside","above"),masks)}
    if sum(v.values())!=int(x.volume.sum()):raise ValueError("volume partition mismatch")
    return v

def compare(raw,dates,target):
    dates=list(dates)
    if len(dates)<2 or dates!=sorted(set(dates)) or any(d>=target for d in dates):
        raise ValueError("explicit distinct ordered prior sessions required")
    if raw.symbol.nunique()!=1 or str(raw.symbol.iloc[0])!="NQ" or not isinstance(raw.ts.dtype,pd.DatetimeTZDtype):
        raise ValueError("single aware NQ root-symbol feed required")
    parts=[interval(raw,d,390)[0] for d in dates]
    opening,end=interval(raw,target,30)
    result={}
    for mode in ("published_rows","exact_row_collapse_sensitivity"):
        transform=lambda x:x if mode=="published_rows" else x.drop_duplicates()
        blocks=[transform(x) for x in parts]
        daily=[dict(date=d,**profile(x)) for d,x in zip(dates,blocks)]
        composite=profile(pd.concat(blocks,ignore_index=True))
        if composite["volume"]!=sum(x["volume"] for x in daily):raise ValueError("composite volume mismatch")
        q=transform(opening)
        last=daily[-1]
        common=max(0.,min(x["vah"] for x in daily)-max(x["val"] for x in daily))
        adj=[max(0.,min(a["vah"],b["vah"])-max(a["val"],b["val"])) for a,b in zip(daily,daily[1:])]
        result[mode]=dict(daily=daily,composite=composite,all_session_common_overlap_points=common,
            adjacent_overlap_points=adj,opening_volume=int(q.volume.sum()),
            opening_against_last=partition(q,last),opening_against_composite=partition(q,composite),
            opening_delta=None)
    return dict(prior_dates=dates,target=target,reference_available_at=pd.Timestamp(dates[-1]+" 16:00",tz="America/New_York").isoformat(),
        opening_observation_available_at=end.isoformat(),**result,manual_merge=None,manual_regime=None,
        manual_acceptance=None,eligible_for_backtest=False)

def main(root):
    hashes={f["file"]:f["sha256"] for f in json.loads(AUDIT.read_text())["files"]}
    parts=[]
    for name in FILES:
        if not name.startswith("NQ_"):continue
        p=Path(root)/name
        if hashlib.sha256(p.read_bytes()).hexdigest()!=hashes[name]:raise ValueError("source hash mismatch")
        parts.append(pd.read_parquet(p))
    raw=pd.concat(parts,ignore_index=True)
    rows=[compare(raw,d,t) for d,t in CASES]
    OUT.write_text(json.dumps(dict(rows=rows,quarantined=True,source_validated=False,approved_for_delta=False,approved_for_backtest=False),indent=2)+chr(10),encoding="utf-8")
    for r in rows:
        a=r["published_rows"];b=r["exact_row_collapse_sensitivity"]
        print(r["prior_dates"],r["target"],"common",a["all_session_common_overlap_points"],"adj",a["adjacent_overlap_points"],"composite",[(k,a["composite"][k]) for k in ("poc","val","vah","volume")],"opening",a["opening_volume"],a["opening_against_last"],a["opening_against_composite"],"collapse shifts",[(k,b["composite"][k]-a["composite"][k]) for k in ("poc","val","vah")],flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root");a=p.parse_args();main(a.root)
