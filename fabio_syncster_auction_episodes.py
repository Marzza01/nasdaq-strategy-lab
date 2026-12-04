"""Closed-minute value-area observations on quarantined reported-volume data."""
from pathlib import Path
import argparse,hashlib,json
from collections import Counter
import pandas as pd
from fabio_syncster_sample_audit import FILES,OUT as AUDIT
from fabio_syncster_composite_context import OUT as COMPOSITES,interval,partition

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fabio_syncster_auction_episodes_2026-12-03.json"

def side(price,p):
    return "below" if price<p["val"] else "above" if price>p["vah"] else "inside"

def observe(x,p):
    if x.empty or not p["val"]<=p["vah"]:raise ValueError("invalid interval or reference")
    rows=[]
    for start,g in x.groupby(x.ts.dt.tz_convert("America/New_York").dt.floor("min"),sort=True):
        closes=sorted(set(float(v) for v in g.loc[g.ts==g.ts.max(),"price"]))
        sides=sorted({side(v,p) for v in closes})
        rows.append(dict(available_at=(start+pd.Timedelta(minutes=1)).isoformat(),volume=partition(g,p),
            close_price=closes[0] if len(closes)==1 else None,possible_close_prices=closes,
            close_side=sides[0] if len(sides)==1 else "ambiguous",
            ambiguous_close_price=len(closes)>1))
    runs=[]
    for row in rows:
        s=row["close_side"]
        if runs and runs[-1]["side"]==s:
            runs[-1]["last_available"]=row["available_at"];runs[-1]["minutes"]+=1
        else:
            runs.append(dict(side=s,first_available=row["available_at"],last_available=row["available_at"],minutes=1))
    transitions=[]
    for a,b in zip(runs,runs[1:]):
        if a["side"] in ("below","above") and b["side"]=="inside":
            transitions.append(dict(prior_side=a["side"],outside_close_minutes=a["minutes"],return_available=b["first_available"],source_failed_auction=None))
    count=Counter(r["close_side"] for r in rows)
    mismatch=sum(r["close_side"] in ("above","below") and r["volume"][r["close_side"]]*2<=sum(r["volume"].values()) for r in rows)
    return dict(minutes=rows,runs=runs,return_inside=transitions,close_counts=dict(count),
        ambiguous_price_minutes=sum(r["ambiguous_close_price"] for r in rows),
        ambiguous_side_minutes=count["ambiguous"],outside_close_without_majority_same_side_volume=mismatch,
        volume={s:sum(r["volume"][s] for r in rows) for s in ("below","inside","above")},manual_acceptance=None,manual_failed_auction=None)

def main(root):
    hashes={f["file"]:f["sha256"] for f in json.loads(AUDIT.read_text())["files"]}
    frames=[]
    for name in FILES:
        if not name.startswith("NQ_"):continue
        p=Path(root)/name
        if hashlib.sha256(p.read_bytes()).hexdigest()!=hashes[name]:raise ValueError("source hash mismatch")
        frames.append(pd.read_parquet(p))
    raw=pd.concat(frames,ignore_index=True)
    results=[]
    for case in json.loads(COMPOSITES.read_text())["rows"]:
        x,end=interval(raw,case["target"],30)
        if pd.Timestamp(case["reference_available_at"])>=x.ts.min():raise ValueError("future reference")
        a=case["published_rows"]
        for name,p,expected in (("last",a["daily"][-1],a["opening_against_last"]),("composite",a["composite"],a["opening_against_composite"])):
            r=observe(x,p)
            if r["volume"]!=expected:raise ValueError("partition differs from archive")
            results.append(dict(target=case["target"],prior_dates=case["prior_dates"],reference=name,reference_available_at=case["reference_available_at"],**r))
            print(case["target"],case["prior_dates"],name,r["close_counts"],"ambiguous prices",r["ambiguous_price_minutes"],"returns",len(r["return_inside"]),"mismatch",r["outside_close_without_majority_same_side_volume"],flush=True)
    OUT.write_text(json.dumps(dict(rows=results,quarantined=True,approved_for_delta=False,eligible_for_backtest=False,source_validated=False),indent=2)+chr(10),encoding="utf-8")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root");a=p.parse_args();main(a.root)
